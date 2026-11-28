"""Two-constraint change demonstration (assignment: change two constraints, regenerate, show the effect).

    python tests/team/api/openapi/make_constraint_demo.py [OUT_DIR]      (default out/constraint-demo)

The original spec (openapi/sqe-units-api.json) is NOT modified. This script writes a demo copy with two changed
requirements, regenerates cases from both specs with the same generator, and prints a case-by-case comparison:
  C1 (boundary)  the max-length quality-check limit N: 20 -> 30. The hard limit is derived from N by the same
                 formula, so H moves too: 10 * (20 + 100) = 1200 -> 10 * (30 + 100) = 1300.
  C2 (rule)      state 12 'Needs checking' becomes a state that may be set manually (moved from system-only to manual).
Run the affected cases against the UNCHANGED application with:
    SQE_CASES_FILE=out/constraint-demo/cases.demo.json pytest ... -k "check- or hard- or enum-12"
They are expected to fail: the specification changed, the implementation did not.
"""

import copy
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, 'sqe-units-api.json')
GEN = os.path.join(HERE, '..', 'generate_cases.py')


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    spec = json.load(open(SPEC, encoding='utf-8'))
    demo = copy.deepcopy(spec)
    body = demo['paths']['/api/units/{id}/']['patch']['requestBody']['content']['application/json']['schema']['properties']
    items = body['target']['items']
    items['x-sqe-check-maxLength'] = 30                           # C1
    items['maxLength'] = 10 * (30 + 100)                          # keep the stated value consistent with the formula
    rules = body['state']['x-sqe-state-rules']                    # C2
    rules['system-only'] = [s for s in rules['system-only'] if s != 12]
    rules['manual'] = sorted(rules['manual'] + [12])
    demo['info']['title'] += ' [DEMO: C1 N 20->30, C2 state 12 manual]'
    demo_spec = os.path.join(out_dir, 'sqe-units-api.demo.json')
    json.dump(demo, open(demo_spec, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)

    orig_cases = os.path.join(out_dir, 'cases.original.json')
    demo_cases = os.path.join(out_dir, 'cases.demo.json')
    for s, o in ((SPEC, orig_cases), (demo_spec, demo_cases)):
        subprocess.run([sys.executable, '-I', '-B', GEN, s, o], check=True)

    a = {c['id']: c for c in json.load(open(orig_cases, encoding='utf-8'))['cases']}
    b = {c['id']: c for c in json.load(open(demo_cases, encoding='utf-8'))['cases']}
    print(f'original spec unchanged: {SPEC}')
    print(f'cases: original {len(a)}, demo {len(b)}; only in original {len(set(a) - set(b))}, only in demo {len(set(b) - set(a))}')
    for cid in sorted(set(a) - set(b)):
        print(f'  REMOVED {cid}  value={a[cid]["value"]}  expect={a[cid]["expect"]}')
    for cid in sorted(set(b) - set(a)):
        print(f'  ADDED   {cid}  value={b[cid]["value"]}  expect={b[cid]["expect"]}')
    changed = [cid for cid in sorted(set(a) & set(b)) if a[cid]['expect'] != b[cid]['expect'] or a[cid]['value'] != b[cid]['value']]
    print(f'same id, changed value or expectation: {len(changed)}')
    for cid in changed:
        print(f'  CHANGED {cid}\n          original value={a[cid]["value"]!s:<18} expect={a[cid]["expect"]}\n          demo     value={b[cid]["value"]!s:<18} expect={b[cid]["expect"]}')
    print(f'unchanged cases: {len(set(a) & set(b)) - len(changed)}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join('out', 'constraint-demo'))
