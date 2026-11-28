"""API coverage inventory and metrics from the generated cases and a JUnit result (standard library only).

    python tests/team/api/coverage_report.py <junit.xml> <out.md>

Every executed/passed figure comes from the JUnit file of a real run; nothing is inferred from the plan.
"""

import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = json.load(open(os.path.join(HERE, 'generated', 'cases.json'), encoding='utf-8'))['cases']

# hand-written test -> requirements (test name prefix)
FR_OF = {
    'test_api_w1_01': ['FR-01'], 'test_api_w1_02': ['FR-02'], 'test_api_w1_03': ['FR-03'], 'test_api_w1_04': ['FR-04'],
    'test_api_w1_05': ['FR-05'], 'test_api_w1_06': ['FR-06'], 'test_api_w1_07': ['FR-01'],
    'test_api_w2_01': ['FR-07'], 'test_api_w2_02': ['FR-08'], 'test_api_w2_03': ['FR-09'], 'test_api_w2_04': ['FR-09'],
    'test_api_w2_05': ['FR-10'], 'test_api_w2_06': ['FR-11'], 'test_api_w2_07': ['FR-11'], 'test_api_w2_08': ['FR-05', 'FR-08'],
    'test_api_dt01': ['FR-08', 'FR-09'], 'test_api_dt02': ['FR-11'], 'test_api_dt03': ['FR-04'], 'test_api_dt04': ['FR-02', 'FR-03'],
    'test_api_st_allowed': ['FR-01', 'FR-08', 'FR-10', 'FR-11'], 'test_api_st_disallowed': ['FR-04', 'FR-09', 'FR-11'],
    'test_api_fr12': ['FR-12'], 'test_api_dc01_put_refusal': ['FR-01'],
}
# role checks: tests whose outcome depends on who acts (team membership or no account)
ROLE = re.compile(r'test_api_(w1_06|w2_03|w2_06|w2_07|dt01|dt02)|test_api_st_(allowed\[T(04|07|08|09|12|14)\]|disallowed\[D0[1456]\])')


def results(junit):
    out = {}
    for tc in ET.parse(junit).getroot().iter('testcase'):
        kids = {c.tag: c for c in tc}
        if kids.keys() & {'failure', 'error'}:
            out[tc.get('name')] = 'FAIL'
        elif 'skipped' in kids:
            out[tc.get('name')] = 'XFAIL' if kids['skipped'].get('type') == 'pytest.xfail' else 'SKIP'
        else:
            out[tc.get('name')] = 'PASS'
    return out


def main(junit, out_md):
    res = results(junit)
    gen = {c['id']: res.get(f"test_generated_case[{c['id']}]", 'NOT RUN') for c in CASES}
    lines = ['# API coverage inventory (Phase 03)', '',
             f'Generated from `tests/team/api/generated/cases.json` ({len(CASES)} cases) and `{os.path.basename(junit)}`. '
             'Result = outcome of the executed test in that run.', '',
             '## 1. Inputs, classes, boundaries and executed cases', '',
             '| Method | Endpoint | Input | In | Valid classes | Invalid classes | 3-point BVA points | Cases | Passed | HTTP results expected | Read-back assertion | FR |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    groups = {}
    for c in CASES:
        groups.setdefault((c['method'], c['path'], c['input'], c['location']), []).append(c)
    for (m, p, name, loc), cs in groups.items():
        ok = lambda c: c['expect']['status'] < 400
        valid = [c['partition'] for c in cs if c['technique'] == 'EP' and ok(c)]
        invalid = [c['partition'] for c in cs if c['technique'] == 'EP' and not ok(c)]
        bva = [c['partition'] for c in cs if c['technique'] == 'BVA']
        statuses = sorted({c['expect']['status'] for c in cs})
        if m == 'PATCH':
            rb = 'accepted: text + state read back; refused: all units unchanged'
        elif any('count' in c['expect'] for c in cs):
            rb = 'count / page size; units unchanged'
        elif any('state' in c['expect'] for c in cs):
            rb = 'text + state in the response; units unchanged'
        else:
            rb = 'status; units unchanged'
        passed = sum(gen[c['id']] == 'PASS' for c in cs)
        lines.append(f"| {m} | `{p}` | `{name}` | {loc} | {', '.join(valid) or '-'} | {', '.join(invalid) or '-'} | "
                     f"{', '.join(bva) or '-'} | {len(cs)} | {passed}/{len(cs)} | {', '.join(map(str, statuses))} | {rb} | {cs[0]['requirement']} |")

    hand = {n: r for n, r in res.items() if not n.startswith('test_generated_case')}
    def count(pattern):
        names = [n for n in hand if re.match(pattern, n)]
        return len(names), sum(hand[n] == 'PASS' for n in names)
    ep = [c for c in CASES if c['technique'] == 'EP' and c['partition'] != 'baseline']
    bva = [c for c in CASES if c['technique'] == 'BVA']
    role = [n for n in hand if ROLE.match(n)]
    fr_pass = {}
    for n, r in hand.items():
        for prefix, frs in FR_OF.items():
            if n.startswith(prefix):
                for fr in frs:
                    fr_pass.setdefault(fr, []).append(r)
    for c in CASES:
        for fr in re.findall(r'FR-\d\d', c['requirement']):
            fr_pass.setdefault(fr, []).append(gen[c['id']])
    metric_rows = [
        ('Operations (endpoint + method) in the focused spec', 4, len({c['operation'] for c in CASES if gen[c['id']] != 'NOT RUN'}), len({c['operation'] for c in CASES if gen[c['id']] == 'PASS'})),
        ('Editor form POST (FR-12, HTTP level)', 1, *count(r'test_api_fr12_02')),
        ('Inputs with generated cases', len(groups), len({k for k, cs in groups.items() if any(gen[c['id']] != 'NOT RUN' for c in cs)}), len({k for k, cs in groups.items() if all(gen[c['id']] == 'PASS' for c in cs)})),
        ('EP partitions (generated, excl. baselines)', len(ep), sum(gen[c['id']] != 'NOT RUN' for c in ep), sum(gen[c['id']] == 'PASS' for c in ep)),
        ('BVA points (generated, 3 per boundary)', len(bva), sum(gen[c['id']] != 'NOT RUN' for c in bva), sum(gen[c['id']] == 'PASS' for c in bva)),
        ('Decision-table rows DT-01..DT-04', 4 + 8 + 18 + 4, *count(r'test_api_dt0[1-4]')),
        ('Allowed transitions T01..T14', 14, *count(r'test_api_st_allowed')),
        ('Disallowed transitions D01..D09', 9, *count(r'test_api_st_disallowed')),
        ('Role checks (outcome depends on the acting user)', len(role), len(role), sum(hand[n] == 'PASS' for n in role)),
        ('Workflow tests W1/W2 and FR-12', None, *count(r'test_api_(w1|w2|fr12)')),
    ]
    lines += ['', '## 2. Coverage metrics (planned / executed / passed)', '', '| Measure | Planned | Executed | Passed |', '|---|---|---|---|']
    for name, planned, executed, passed in metric_rows:
        lines.append(f"| {name} | {planned if planned is not None else executed} | {executed} | {passed} |")
    lines += ['', 'Disallowed transitions start from states 0, 10, 11, 20 and 30: every state reachable through W1/W2 has at least one. '
              'States 12 and 100 are set only by Weblate itself (see test_state_transitions.py).', '',
              '## 3. Requirements with API evidence', '', '| FR | API tests (incl. generated) | Passed | API level |', '|---|---|---|---|']
    for fr in sorted(fr_pass):
        rs = fr_pass[fr]
        lines.append(f"| {fr} | {len(rs)} | {rs.count('PASS')} | {'all passed' if rs.count('PASS') == len(rs) else 'FAILURES'} |")
    lines += ['', 'API level only: unit, browser and non-functional tests are still to run, so no requirement is FULLY VERIFIED yet (GQM-01).']
    totals = {k: list(res.values()).count(k) for k in ('PASS', 'FAIL', 'SKIP', 'XFAIL')}
    lines += ['', f"Run totals from the JUnit file: {len(res)} tests, {totals['PASS']} passed, {totals['FAIL']} failed, "
              f"{totals['XFAIL']} expected failures (strict xfail, defect candidate DC-01), {totals['SKIP']} skipped."]
    open(out_md, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[-30:]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
