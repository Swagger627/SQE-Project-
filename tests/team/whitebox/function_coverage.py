"""Function-level statement and branch coverage of the inventoried W1/W2 functions (standard library only).

    python tests/team/whitebox/function_coverage.py out/whitebox/coverage.json out/whitebox/function_coverage.md

Reads coverage.py's JSON report. Each function's body lines come from the AST of the pinned source
(scripts/source_inventory.py: same IDs and qualified names as docs/test-basis.md section 5). A statement or
branch belongs to a function when its line (for a branch: its source line) lies inside the function body.
Missing lines and branch arcs are listed so every gap can be traced to the source.
"""

import ast
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'scripts'))
from source_inventory import FUNCTIONS, ROOT, find  # noqa: E402

IN_SCOPE_EXCLUDED = {'F01', 'F05', 'F06', 'F26', 'F27'}  # measured but outside the 100% gate (test-basis.md section 5)


def body_range(path, qual):
    node = find(ast.parse(open(os.path.join(ROOT, path), encoding='utf-8').read()), qual)
    first = node.body[0]
    if isinstance(first, ast.Expr) and isinstance(getattr(first, 'value', None), ast.Constant) and len(node.body) > 1:
        first = node.body[1]  # the docstring is not an executable statement
    return first.lineno, node.end_lineno


def file_data(report, path):
    for key, data in report['files'].items():
        if key.replace('\\', '/').endswith('weblate/' + path):
            return data
    return None


def pct(hit, total):
    return 100.0 if total == 0 else 100.0 * hit / total


def main(json_path, out_md):
    report = json.load(open(json_path, encoding='utf-8'))
    rows, sums = [], {'in': [0, 0, 0, 0], 'out': [0, 0, 0, 0]}
    for fid, path, qual in FUNCTIONS:
        lo, hi = body_range(path, qual)
        data = file_data(report, path)
        if data is None:
            rows.append((fid, path, qual, lo, hi, 0, 0, 0, 0, ['file not imported'], []))
            continue
        inside = lambda line: lo <= line <= hi
        hit_l = [l for l in data['executed_lines'] if inside(l)]
        miss_l = [l for l in data['missing_lines'] if inside(l)]
        hit_b = [b for b in data.get('executed_branches', []) if inside(b[0])]
        miss_b = [b for b in data.get('missing_branches', []) if inside(b[0])]
        rows.append((fid, path, qual, lo, hi, len(hit_l), len(hit_l) + len(miss_l), len(hit_b), len(hit_b) + len(miss_b), miss_l, miss_b))
        group = 'out' if fid in IN_SCOPE_EXCLUDED else 'in'
        for i, v in enumerate((len(hit_l), len(hit_l) + len(miss_l), len(hit_b), len(hit_b) + len(miss_b))):
            sums[group][i] += v

    lines = ['# Function-level coverage (selected W1/W2 scope)', '',
             f'Source: `{os.path.basename(json_path)}` (coverage.py, branch mode). Body lines from the pinned source AST.', '',
             '| ID | Function | Body lines | Statements | Stmt % | Branches | Branch % | Missing lines | Missing branches (from→to; negative = exit) | Gate |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for fid, path, qual, lo, hi, hl, tl, hb, tb, ml, mb in rows:
        gate = 'excluded (measured)' if fid in IN_SCOPE_EXCLUDED else 'in scope'
        ml_s = ', '.join(map(str, ml)) or '-'
        mb_s = ', '.join(f'{a}→{b}' for a, b in mb) or '-'
        lines.append(f'| {fid} | `{path}` `{qual}` | {lo}-{hi} | {hl}/{tl} | {pct(hl, tl):.1f} | {hb}/{tb} | {pct(hb, tb):.1f} | {ml_s} | {mb_s} | {gate} |')
    i, o = sums['in'], sums['out']
    totals = report['totals']
    lines += ['', '## Totals', '', '| Scope | Statements | Stmt % | Branches | Branch % |', '|---|---|---|---|---|',
              f'| **22 in-scope functions (100% gate)** | {i[0]}/{i[1]} | **{pct(i[0], i[1]):.1f}** | {i[2]}/{i[3]} | **{pct(i[2], i[3]):.1f}** |',
              f'| 5 excluded functions (measured only) | {o[0]}/{o[1]} | {pct(o[0], o[1]):.1f} | {o[2]}/{o[3]} | {pct(o[2], o[3]):.1f} |',
              f"| Whole Weblate package (for comparison; tests target only W1/W2) | {totals['covered_lines']}/{totals['num_statements']} | {pct(totals['covered_lines'], totals['num_statements']):.1f} | "
              f"{totals.get('covered_branches', 0)}/{totals.get('num_branches', 0)} | {pct(totals.get('covered_branches', 0), totals.get('num_branches', 0)):.1f} |"]
    open(out_md, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[-6:]))
    return rows, i


def gate(rows, i):
    """CI coverage gate (--gate): every one of the 22 in-scope functions must have 100% statements and branches.

    The scope is fixed by source_inventory.FUNCTIONS minus the 5 functions listed in IN_SCOPE_EXCLUDED (disclosed in
    docs/test-basis.md section 5). The gate also fails when the scope is not exactly 22 functions or a function's
    file is missing from the coverage report, so a shrinking scope cannot produce a green result.
    """
    problems = []
    in_scope = [r for r in rows if r[0] not in IN_SCOPE_EXCLUDED]
    if len(in_scope) != 22:
        problems.append(f'{len(in_scope)} in-scope functions, expected 22')
    for fid, path, qual, lo, hi, hl, tl, hb, tb, ml, mb in in_scope:
        if ml == ['file not imported'] or tl == 0:
            problems.append(f'{fid} {qual}: no coverage data')
        elif hl < tl or hb < tb:
            problems.append(f'{fid} {qual}: statements {hl}/{tl}, branches {hb}/{tb}; missing lines {ml}, branches {mb}')
    if i[0] < i[1] or i[2] < i[3]:
        problems.append(f'in-scope totals: statements {i[0]}/{i[1]}, branches {i[2]}/{i[3]}')
    for p in problems:
        print(f'FAIL: {p}')
    print('COVERAGE GATE ' + ('FAILED' if problems else f'PASSED: 22 functions, statements {i[0]}/{i[1]} (100%), branches {i[2]}/{i[3]} (100%)'))
    return 1 if problems else 0


if __name__ == '__main__':
    result = main(sys.argv[1], sys.argv[2])
    if '--gate' in sys.argv[3:]:
        sys.exit(gate(*result))
