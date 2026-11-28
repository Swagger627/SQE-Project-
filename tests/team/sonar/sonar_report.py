"""Export SonarQube results for the W1/W2 analysis (standard library only; token from $SONAR_TOKEN, never printed).

    python tests/team/sonar/sonar_report.py out/sonar

Writes raw JSON (measures, per-file measures, issues, hotspots, gate status, function complexity) and
sonar_summary.md. Findings are split into application code (upstream/weblate) and test code (tests/team);
application findings are additionally marked when they fall inside one of the inventoried W1/W2 functions.
"""

import ast
import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from source_inventory import FUNCTIONS, ROOT as SRC, find  # noqa: E402

BASE = 'http://127.0.0.1:9000'
METRICS = ('ncloc,functions,complexity,cognitive_complexity,duplicated_lines_density,duplicated_blocks,duplicated_lines,'
           'bugs,vulnerabilities,code_smells,security_hotspots,sqale_index,sqale_debt_ratio,sqale_rating,reliability_rating,'
           'security_rating,security_review_rating,coverage,line_coverage,branch_coverage,lines_to_cover,uncovered_lines,'
           'conditions_to_cover,uncovered_conditions,software_quality_maintainability_issues,software_quality_reliability_issues,'
           'software_quality_security_issues,software_quality_maintainability_rating,software_quality_reliability_rating,'
           'software_quality_security_rating')


def get(path, **params):
    token = os.environ['SONAR_TOKEN']
    req = urllib.request.Request(f'{BASE}{path}?{urllib.parse.urlencode(params)}',
                                 headers={'Authorization': 'Basic ' + base64.b64encode(f'{token}:'.encode()).decode()})
    return json.load(urllib.request.urlopen(req, timeout=120))


def paged(path, key, **params):
    out, page = [], 1
    while True:
        data = get(path, p=page, ps=500, **params)
        out += data[key]
        total = data.get('paging', data.get('total', {}))
        total = total.get('total', 0) if isinstance(total, dict) else total
        if page * 500 >= total:
            return out
        page += 1


def function_ranges():
    ranges = []
    for fid, path, qual in FUNCTIONS:
        node = find(ast.parse(open(os.path.join(SRC, path), encoding='utf-8').read()), qual)
        first = min([d.lineno for d in node.decorator_list] + [node.lineno])
        ranges.append((fid, 'upstream/weblate/weblate/' + path, first, node.end_lineno, qual))
    return ranges


def in_function(ranges, component_path, line):
    for fid, path, lo, hi, qual in ranges:
        if component_path == path and line and lo <= line <= hi:
            return fid
    return ''


def rating(value):
    return {'1.0': 'A', '2.0': 'B', '3.0': 'C', '4.0': 'D', '5.0': 'E'}.get(value, value)


def main(out):
    ranges = function_ranges()
    project = get('/api/measures/component', component='sqe-weblate', metricKeys=METRICS)
    files = get('/api/measures/component_tree', component='sqe-weblate', qualifiers='FIL,UTS', metricKeys=METRICS, ps=500)
    gate = get('/api/qualitygates/project_status', projectKey='sqe-weblate')
    gate_def = get('/api/qualitygates/get_by_project', project='sqe-weblate')
    issues = paged('/api/issues/search', 'issues', componentKeys='sqe-weblate', additionalFields='rules')
    hotspots = paged('/api/hotspots/search', 'hotspots', project='sqe-weblate')
    cx_issues = paged('/api/issues/search', 'issues', componentKeys='sqe-weblate-complexity', rules='python:FunctionComplexity')
    for name, data in (('measures', project), ('files', files), ('gate', gate), ('gate_definition', gate_def),
                       ('issues', issues), ('hotspots', hotspots), ('function_complexity_issues', cx_issues)):
        json.dump(data, open(os.path.join(out, f'{name}.json'), 'w', encoding='utf-8'), indent=1)

    m = {x['metric']: x.get('value', x.get('period', {}).get('value')) for x in project['component']['measures']}
    lines = ['# SonarQube results (project sqe-weblate)', '',
             f"Quality gate (Sonar way, unchanged): **{gate['projectStatus']['status']}**", '',
             '| Condition | Metric | Operator | Threshold | Actual | Status |', '|---|---|---|---|---|---|']
    for c in gate['projectStatus'].get('conditions', []):
        lines.append(f"| {c.get('periodIndex', '')} | {c['metricKey']} | {c['comparator']} | {c.get('errorThreshold')} | {c.get('actualValue')} | {c['status']} |")
    lines += ['', '## Project measures (application modules + test code)', '', '| Metric | Value |', '|---|---|']
    for key in METRICS.split(','):
        if key in m:
            value = rating(m[key]) if key.endswith('rating') else m[key]
            lines.append(f'| {key} | {value} |')
    lines += ['', '## Per file', '', '| File | ncloc | complexity | cognitive | code smells | bugs | vulnerabilities | hotspots | duplicated % | coverage % |',
              '|---|---|---|---|---|---|---|---|---|---|']
    tests = [c['path'] for c in files['components'] if c.get('qualifier') == 'UTS']
    for comp in sorted((c for c in files['components'] if c.get('qualifier') != 'UTS'), key=lambda c: c['path']):
        fm = {x['metric']: x.get('value') for x in comp['measures']}
        lines.append(f"| `{comp['path']}` | {fm.get('ncloc')} | {fm.get('complexity')} | {fm.get('cognitive_complexity')} | {fm.get('code_smells')} | "
                     f"{fm.get('bugs')} | {fm.get('vulnerabilities')} | {fm.get('security_hotspots')} | {fm.get('duplicated_lines_density')} | {fm.get('coverage')} |")

    lines += ['', f'Test files analysed as test code (Sonar computes no size or complexity measures for them): {len(tests)}.']
    lines += ['', '## Issues', '', '| # | Code | Rule | Type / impact | Severity | Location | W1/W2 function | Message |', '|---|---|---|---|---|---|---|---|']
    for i, issue in enumerate(sorted(issues, key=lambda x: (x['component'], x.get('line', 0))), 1):
        path = issue['component'].split(':', 1)[1]
        code = 'test' if path.startswith('tests/') else 'application'
        impacts = ', '.join(f"{x['softwareQuality']}:{x['severity']}" for x in issue.get('impacts', []))
        lines.append(f"| {i} | {code} | {issue['rule']} | {issue.get('type', '')} / {impacts} | {issue.get('severity', '')} | "
                     f"`{path}:{issue.get('line', '')}` | {in_function(ranges, path, issue.get('line'))} | {issue['message'].replace('|', '/')} |")
    lines += ['', '## Security hotspots', '', '| # | Rule | Category | Probability | Location | W1/W2 function | Message |', '|---|---|---|---|---|---|---|']
    for i, h in enumerate(hotspots, 1):
        path = h['component'].split(':', 1)[1]
        lines.append(f"| {i} | {h.get('ruleKey')} | {h.get('securityCategory')} | {h.get('vulnerabilityProbability')} | `{path}:{h.get('line', '')}` | "
                     f"{in_function(ranges, path, h.get('line'))} | {h['message'].replace('|', '/')} |")

    lines += ['', '## Cyclomatic complexity per inventoried function (Sonar rule python:FunctionComplexity, threshold 0)', '',
              '| ID | Function | Sonar complexity | AST estimate (source_inventory.py) |', '|---|---|---|---|']
    sonar_cx = {}
    for issue in cx_issues:
        path = issue['component'].split(':', 1)[1]
        fid = in_function(ranges, path, issue.get('line'))
        found = re.search(r'complexity of (\d+)', issue['message'])
        if fid and found and fid not in sonar_cx:
            sonar_cx[fid] = int(found.group(1))
    estimates = {}
    import subprocess
    inv = subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'scripts', 'source_inventory.py')], capture_output=True, text=True).stdout
    for row in inv.splitlines():
        cells = [c.strip() for c in row.strip('|').split('|')]
        if cells and re.fullmatch(r'F\d\d', cells[0]):
            estimates[cells[0]] = cells[-1]
    for fid, path, lo, hi, qual in ranges:
        lines.append(f'| {fid} | `{qual}` | {sonar_cx.get(fid, "not reported")} | {estimates.get(fid)} |')
    open(os.path.join(out, 'sonar_summary.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:12]))
    print(f'issues: {len(issues)}, hotspots: {len(hotspots)}, function complexity values: {len(sonar_cx)}')


if __name__ == '__main__':
    main(sys.argv[1])
