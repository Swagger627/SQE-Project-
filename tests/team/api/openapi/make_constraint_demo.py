"""Constraint-change demonstration (assignment: change two constraints, regenerate, show the effect).

Derives a DEMO copy of the authoritative spec with two changed requirements for the allocation quantity
(BuildAllocationItem.quantity), regenerates test data from both specs and prints the case-by-case diff.
The authoritative spec tests/team/api/openapi/sqe-build-api.json is never modified.

  C1 precision    multipleOf 0.00001 -> 0.01        ("allocate in hundredths of a unit")
  C2 lower limit  > 0 (exclusive) -> >= 1 (inclusive) ("allocate at least one whole unit")

These are hypothetical requirement changes. The running InvenTree 1.7.3 still implements 5 decimal
places and > 0, so API tests driven by the demo data are EXPECTED to fail where old and new rules differ.

Usage:  python tests/team/api/openapi/make_constraint_demo.py [OUT_DIR]   (default out/constraint-demo)
"""

import copy
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import generate_test_data as gen  # noqa: E402

CHANGES = [
    ('C1', 'multipleOf', 0.00001, 0.01),
    ('C2', 'minimum / exclusiveMinimum', (0, True), (1, False)),
]


def demo_spec(spec):
    demo = copy.deepcopy(spec)
    q = demo['components']['schemas']['BuildAllocationItem']['properties']['quantity']
    assert (q['multipleOf'], q['minimum'], q['exclusiveMinimum']) == (0.00001, 0, True), 'baseline changed; update the demo'
    q['multipleOf'] = 0.01                       # C1
    q['minimum'], q['exclusiveMinimum'] = 1, False  # C2
    demo['info']['title'] = 'DEMO (not authoritative): ' + demo['info']['title']
    demo['info']['x-sqe-demo-changes'] = [f'{cid}: quantity {what} {old} -> {new}' for cid, what, old, new in CHANGES]
    return demo


def main(out_dir='out/constraint-demo'):
    os.makedirs(out_dir, exist_ok=True)
    spec = json.load(open(gen.DEFAULTS['spec'], encoding='utf-8'))
    ctx = json.load(open(gen.DEFAULTS['context'], encoding='utf-8'))
    demo = demo_spec(spec)
    gen.write_json(demo, f'{out_dir}/sqe-build-api.demo.json')
    original, changed = gen.generate(spec, ctx), gen.generate(demo, ctx)
    gen.write_json(original, f'{out_dir}/test_data.original.json')
    gen.write_json(changed, f'{out_dir}/test_data.demo.json')
    report = gen.diff(original, changed)
    with open(f'{out_dir}/diff.txt', 'w', encoding='utf-8', newline='\n') as f:
        f.write(report + '\n')
    print(report)
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
