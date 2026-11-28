"""Mutation results from Cosmic Ray session files (standard library only).

    python tests/team/mutation/mutation_report.py out/mutation/mutation_summary.md out/mutation/validators.sqlite out/mutation/permissions.sqlite

For each session: generated work items, items skipped by the line filter (outside the selected functions),
executed mutants, killed, survived, incompetent, timeouts and abnormal exits, per operator and in total, plus every
surviving mutant with its location, function and diff. Mutation score = killed / (executed - incompetent).
Equivalent mutants are classified by hand in docs/white-box-testing.md; the score with them excluded is
reported there.
"""

import ast
import collections
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'scripts'))
from source_inventory import FUNCTIONS, ROOT, find  # noqa: E402


def function_of(module_path, line):
    rel = module_path.split('/weblate/', 1)[1] if '/weblate/' in module_path else module_path
    for fid, path, qual in FUNCTIONS:
        if path == rel:
            node = find(ast.parse(open(os.path.join(ROOT, path), encoding='utf-8').read()), qual)
            first = min([d.lineno for d in node.decorator_list] + [node.lineno])
            if first <= line <= node.end_lineno:
                return f'{fid} {qual}'
    return '-'


def outcome(worker, test, output):
    if worker == 'SKIPPED':
        return 'skipped'
    if worker == 'ABNORMAL':
        return 'abnormal'
    if output and 'timeout' in output.lower()[-300:] and test == 'KILLED':
        return 'timeout'
    return (test or 'pending').lower()


def main(out_md, *sessions):
    lines = ['# Mutation testing results (Cosmic Ray 8.9.0)', '']
    total = collections.Counter()
    survivors = []
    for db in sessions:
        name = os.path.splitext(os.path.basename(db))[0]
        con = sqlite3.connect(db)
        rows = con.execute('''select m.module_path, m.operator_name, m.occurrence, m.start_pos_row, m.job_id,
                                     r.worker_outcome, r.test_outcome, r.output, r.diff
                              from mutation_specs m left join work_results r on r.job_id = m.job_id''').fetchall()
        per_op = collections.defaultdict(collections.Counter)
        counts = collections.Counter()
        for module, op, occ, line, job, worker, test, output, diff in rows:
            o = outcome(worker, test, output) if worker else 'pending'
            counts[o] += 1
            per_op[op.split('_')[0] if op.startswith('core/ReplaceBinaryOperator') or op.startswith('core/ReplaceComparisonOperator') else op][o] += 1
            if o == 'survived':
                survivors.append((name, module, line, op, occ, job, function_of(module, line), diff))
        executed = sum(v for k, v in counts.items() if k not in ('skipped', 'pending'))
        valid = executed - counts['incompetent']
        killed = counts['killed'] + counts['timeout']
        score = 100.0 * killed / valid if valid else 0.0
        total.update(counts)
        lines += [f'## Session `{name}`', '',
                  '| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |',
                  '|---|---|---|---|---|---|---|---|---|---|',
                  f"| {len(rows)} | {counts['skipped']} | {counts['pending']} | {executed} | {counts['killed']} | {counts['timeout']} | {counts['survived']} | "
                  f"{counts['incompetent']} | {counts['abnormal']} | **{score:.1f}%** ({killed}/{valid}) |", '',
                  '| Operator | Executed | Killed | Survived | Other |', '|---|---|---|---|---|']
        for op, c in sorted(per_op.items()):
            ex = sum(v for k, v in c.items() if k not in ('skipped', 'pending'))
            if ex:
                lines.append(f"| `{op}` | {ex} | {c['killed'] + c['timeout']} | {c['survived']} | {ex - c['killed'] - c['timeout'] - c['survived']} |")
        lines.append('')
    executed = sum(v for k, v in total.items() if k not in ('skipped', 'pending'))
    valid = executed - total['incompetent']
    killed = total['killed'] + total['timeout']
    lines += ['## Total', '', f"Executed {executed}, killed {killed}, survived {total['survived']}, incompetent {total['incompetent']}, "
              f"abnormal {total['abnormal']}, pending {total['pending']}. **Mutation score {100.0 * killed / valid if valid else 0:.1f}% ({killed}/{valid})** "
              '(before equivalent mutants are excluded).', '', '## Surviving mutants', '']
    for i, (name, module, line, op, occ, job, func, diff) in enumerate(survivors, 1):
        body = '\n'.join(l for l in (diff or '').splitlines() if l.startswith(('+', '-')) and not l.startswith(('+++', '---')))
        lines += [f'### S{i:02d} `{name}` line {line}, `{op}` (occurrence {occ}), function {func}', '', f'job `{job}`', '', '```diff', body, '```', '']
    open(out_md, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('\n'.join(l for l in lines if l.startswith('|') or l.startswith('Executed')))


if __name__ == '__main__':
    main(sys.argv[1], *sys.argv[2:])
