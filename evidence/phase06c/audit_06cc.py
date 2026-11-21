"""Checkpoint 06C-C audit: verify the Phase 06C claims against the committed files (run from the repo root).

Reads only files: the spec, the generated data, the test module and the saved JUnit / pytest outputs.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, 'tests/team/api')
import generate_test_data as gen  # noqa: E402

fails = []


def check(cond, label):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond:
        fails.append(label)


def suite(path):
    r = ET.parse(path).getroot()
    s = r if r.tag == 'testsuite' else r.find('testsuite')
    cases = s.findall('testcase')
    return s, cases


data = json.load(open(gen.DEFAULTS['out'], encoding='utf-8'))
regen = gen.generate(json.load(open(gen.DEFAULTS['spec'], encoding='utf-8')), json.load(open(gen.DEFAULTS['context'], encoding='utf-8')))
ids = [c['id'] for c in data['cases']]
check(json.loads(json.dumps(regen)) == data, 'committed generated file equals a fresh generation from the spec')
check(len(ids) == 184 and len(set(ids)) == 184, f'{len(ids)} cases, {len(set(ids))} unique ids')
ep = sum(c['technique'] == 'EP' for c in data['cases']); bva = sum(c['technique'] == 'BVA' for c in data['cases'])
check((ep, bva) == (154, 30), f'EP {ep}, BVA {bva}')

executed_ops = ('build_allocate', 'build_finish')
FUNC = {'build_allocate': 'test_generated_allocate', 'build_finish': 'test_generated_finish_input_validation'}
# key by (test function, case id without operation): allocate and finish share path-id suffixes
gen_exec = {(FUNC[c['operation']], c['id'].split(':', 1)[1]) for c in data['cases'] if c['operation'] in executed_ops}
pending = [c for c in data['cases'] if c['operation'] not in executed_ops]
check(len(gen_exec) == 55 and len(pending) == 129, f'executed-operation cases {len(gen_exec)}, pending {len(pending)}')
by_op = {}
for c in pending:
    by_op[c['operation']] = by_op.get(c['operation'], 0) + 1
print('     pending by operation:', dict(sorted(by_op.items())))

src = open('tests/team/api/test_generated_data.py', encoding='utf-8').read()
check("json.load(open(GENERATED" in src and "select('build_allocate')" in src and "select('build_finish')" in src,
      'test module parameterises from the generated file (no hard-coded values)')
_, run2 = suite('evidence/phase06c/junit_generated_run2.xml')
params = {(tc.get('name').split('[')[0], re.search(r'\[(.*)\]$', tc.get('name')).group(1)) for tc in run2}
check(params == gen_exec, f'the 55 executed test ids are exactly the generator case ids ({len(params)} matched)')

s, reg = suite('evidence/phase06c/junit_full_regression.xml')
skipped = [tc for tc in reg if tc.find('skipped') is not None]
failed = [tc for tc in reg if tc.find('failure') is not None or tc.find('error') is not None]
check((s.get('tests'), len(failed), len(skipped)) == ('84', 0, 1), f"regression: {s.get('tests')} tests, {len(failed)} failed, {len(skipped)} skipped/xfail -> {int(s.get('tests')) - len(failed) - len(skipped)} passed")
xf = skipped[0]
check('invalid-line-of-another-build' in xf.get('name') and 'DC-05' in (xf.find('skipped').get('message') or ''),
      f"the only non-pass is the DC-05 xfail: {xf.get('name')}")
check("pytest.mark.xfail(strict=True" in src and "'DC-05" in src, 'DC-05 is xfail(strict=True) with the defect reference')
check("assert status == expected_status" in src and "assert after == before" in src,
      'the xfail case still asserts the expected behaviour (400, error at input, no change)')
tr = open('docs/traceability.md', encoding='utf-8').read()
check('FULLY VERIFIED**:' not in tr.split('## 1.')[1].split('## 2.')[0] and 'DC-05' in tr,
      'no FR marked FULLY VERIFIED; DC-05 listed as a candidate, not as a pass')

demo = open('evidence/phase06c/constraint-demo/api_run_with_demo_data.txt', encoding='utf-8').read()
check('2 failed, 12 passed' in demo and 'quantity:BVA:lower-below' in demo and 'invalid-too-many-decimal-places' in demo,
      'constraint demo: 2 failed (lower-below, too-many-decimal-places), 12 passed')
d = open('evidence/phase06c/constraint-demo/diff.txt', encoding='utf-8').read()
check(d.count('CHANGED') == 11 and 'lower-at  value \'0.00000\' -> \'1.00\', expected invalid -> valid' in d,
      'demo diff: 11 changed cases, lower-at invalid -> valid')
run1 = open('evidence/phase06c/05_generated_api_run1.txt', encoding='utf-8').read()
check('2 failed, 52 passed, 1 xfailed' in run1, 'historical failed run 1 preserved (2 failed, 52 passed, 1 xfailed)')
print('\nRESULT:', 'PASS' if not fails else f'FAIL ({len(fails)})')
sys.exit(1 if fails else 0)
