"""SonarQube quality gate for CI (standard library only; called by scripts/ci/sonar.sh after the scanner).

    SONAR_TOKEN=... python ci_gate.py <report-task.txt> <output folder>

1. Waits for the server-side analysis task (report-task.txt from the scanner) to finish.
2. Records the gate status before any review (gate_before.json).
3. Resolves the reviewed false positives in reviewed_issues.json (each must match exactly one open issue by rule,
   file and line, otherwise the step fails), with the justification as a comment.
4. Waits for the recomputed gate and records it (gate_after.json), with measures and issues.
Exit code 0 only when the final gate status is OK. Nothing else is changed on the server.
"""

import base64
import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = os.environ.get('SONAR_URL', 'http://127.0.0.1:9000')
PROJECT = 'sqe-weblate'
HERE = os.path.dirname(os.path.abspath(__file__))
AUTH = 'Basic ' + base64.b64encode((os.environ['SONAR_TOKEN'] + ':').encode()).decode()
METRICS = ('software_quality_reliability_rating,software_quality_security_rating,software_quality_maintainability_rating,'
           'security_review_rating,security_hotspots,software_quality_reliability_issues,software_quality_security_issues,'
           'software_quality_maintainability_issues,duplicated_lines_density,coverage,line_coverage,branch_coverage,ncloc')


def api(method, path, params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == 'POST' else None
    url = BASE + path + ('?' + urllib.parse.urlencode(params) if params and method == 'GET' else '')
    req = urllib.request.Request(url, data=data, method=method, headers={'Authorization': AUTH})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode()
    return json.loads(body) if body else {}


def gate_status():
    return api('GET', '/api/qualitygates/project_status', {'projectKey': PROJECT})['projectStatus']


def show(title, status):
    print(f"== {title}: {status['status']}")
    for c in status.get('conditions', []):
        print(f"   {c['status']:5} {c['metricKey']} {c['comparator']} {c['errorThreshold']}: actual {c.get('actualValue')}")


def main(report_task, out):
    task = dict(line.split('=', 1) for line in open(report_task, encoding='utf-8').read().splitlines() if '=' in line)
    for _ in range(120):
        ce = api('GET', '/api/ce/task', {'id': task['ceTaskId']})['task']
        if ce['status'] in ('SUCCESS', 'FAILED', 'CANCELED'):
            break
        time.sleep(5)
    print(f"analysis task {task['ceTaskId']}: {ce['status']}")
    if ce['status'] != 'SUCCESS':
        return 1
    before = gate_status()
    show('quality gate before the review of false positives', before)
    json.dump(before, open(os.path.join(out, 'gate_before.json'), 'w'), indent=1)

    reviewed = json.load(open(os.path.join(HERE, 'reviewed_issues.json'), encoding='utf-8'))['false_positive']
    for item in reviewed:
        issues = api('GET', '/api/issues/search', {'components': PROJECT, 'rules': item['rule'], 'ps': 500,
                                                   'issueStatuses': 'OPEN,CONFIRMED'})['issues']
        match = [i for i in issues if i['component'] == f"{PROJECT}:{item['file']}" and i.get('line') == item['line']]
        if len(match) != 1:
            print(f"FAIL: reviewed issue {item['rule']} {item['file']}:{item['line']} matched {len(match)} open issues")
            return 1
        api('POST', '/api/issues/do_transition', {'issue': match[0]['key'], 'transition': 'falsepositive'})
        api('POST', '/api/issues/add_comment', {'issue': match[0]['key'], 'text': f"{item['observation']}: {item['justification']}"})
        print(f"resolved as false positive (reviewed, {item['observation']}): {item['rule']} {item['file']}:{item['line']}")

    after = gate_status()
    for _ in range(30):  # the server recomputes the measures after an issue changes
        if after['status'] != before['status'] or not reviewed:
            break
        time.sleep(2)
        after = gate_status()
    show('quality gate after the review (the enforced result)', after)
    json.dump(after, open(os.path.join(out, 'gate_after.json'), 'w'), indent=1)
    measures = api('GET', '/api/measures/component', {'component': PROJECT, 'metricKeys': METRICS})['component']['measures']
    json.dump(measures, open(os.path.join(out, 'measures.json'), 'w'), indent=1)
    issues = api('GET', '/api/issues/search', {'components': PROJECT, 'ps': 500, 'additionalFields': 'comments'})
    json.dump(issues, open(os.path.join(out, 'issues.json'), 'w'), indent=1)
    for m in sorted(measures, key=lambda m: m['metric']):
        print(f"   {m['metric']}: {m.get('value')}")
    print('SONARQUBE QUALITY GATE ' + ('PASSED' if after['status'] == 'OK' else f"FAILED ({after['status']})"))
    return 0 if after['status'] == 'OK' else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
