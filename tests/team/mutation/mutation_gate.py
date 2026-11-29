"""CI mutation gate: combine the shard sessions of one CI run and decide pass or fail (standard library only).

    python mutation_gate.py <directory with <session>-<shard>.sqlite files> <summary.md>

For each session (validators, permissions) the gate checks:
  1. completeness: every shard file is present, all shards were made from the same set of mutants, no mutant is
     left without a result, and every mutant inside the line filter was executed exactly once;
  2. execution: every executed mutant finished normally (no worker exception or timeout);
  3. survivors: every surviving mutant is one of the reviewed equivalent mutants in equivalent_mutants.json, and
     every listed equivalent mutant is still a survivor (the list must match the run).
Thresholds (justified in docs/ci-defects-quality-gates.md): mutation score without the equivalent mutants = 100%
(any killable survivor fails), and the total number of executed mutants must be the 275 of the pinned source
(fewer means a filter or shard silently dropped mutants). Exit code 0 = gate passed.
"""

import glob
import json
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SESSIONS = {'validators': 'trans/validators.py', 'permissions': 'auth/permissions.py'}
EXPECTED_TOTAL = 275  # Phase 04 run 1 (docs/white-box-testing.md section 7.2) on the pinned source
KEY = 'operator_name, occurrence, start_pos_row, start_pos_col'


def load(path):
    db = sqlite3.connect(path)
    rows = db.execute(f"""select {KEY}, r.worker_outcome, r.output, r.test_outcome
                          from mutation_specs m left join work_results r on r.job_id = m.job_id""").fetchall()
    db.close()
    return rows


def main(folder, summary_path):
    equivalents = json.load(open(os.path.join(HERE, 'equivalent_mutants.json'), encoding='utf-8'))['equivalent']
    problems, lines = [], []
    totals = {'executed': 0, 'killed': 0, 'incompetent': 0, 'survived': 0, 'equivalent': 0}
    lines += ['| Session | Shards | Mutants executed | Killed | Incompetent | Survived | of which reviewed equivalent | Unexpected survivors |',
              '|---|---|---|---|---|---|---|---|']
    for session, module in SESSIONS.items():
        files = sorted(glob.glob(os.path.join(folder, f'{session}-*.sqlite')), key=lambda p: int(re.search(r'-(\d+)\.sqlite$', p).group(1)))
        if not files:
            problems.append(f'{session}: no shard results found')
            continue
        indices = [int(re.search(r'-(\d+)\.sqlite$', p).group(1)) for p in files]
        if indices != list(range(len(files))):
            problems.append(f'{session}: shard files {indices} are not 0..{len(files) - 1}')
        universe, executed, seen = None, {}, set()
        for path in files:
            rows = load(path)
            inside = {r[:4] for r in rows if r[5] != 'Filtered line-filter'}
            if universe is None:
                universe = inside
            elif inside != universe:
                problems.append(f'{session}: {os.path.basename(path)} was made from a different set of mutants')
            for r in rows:
                key, worker, output, outcome = r[:4], r[4], r[5], r[6]
                if worker is None:
                    problems.append(f'{session}: mutant {key} in {os.path.basename(path)} has no result')
                elif worker == 'SKIPPED':
                    continue
                elif worker != 'NORMAL':
                    problems.append(f'{session}: mutant {key} ended abnormally ({worker})')
                elif key in seen:
                    problems.append(f'{session}: mutant {key} executed twice')
                else:
                    seen.add(key)
                    executed[key] = outcome
        missing = universe - seen
        if missing:
            problems.append(f'{session}: {len(missing)} mutants inside the line filter were not executed')
        listed = {(e['operator'], e['occurrence'], e['line'], e['column']): e['id'] for e in equivalents if e['module'] == module}
        survivors = {k for k, o in executed.items() if o == 'SURVIVED'}
        unexpected = sorted(survivors - set(listed))
        stale = sorted(set(listed) - survivors)
        for k in unexpected:
            problems.append(f'{session}: killable survivor {k[0]} occurrence {k[1]} at {module} L{k[2]} col {k[3]} (not a reviewed equivalent mutant)')
        for k in stale:
            problems.append(f'{session}: listed equivalent mutant {listed[k]} ({k[0]} L{k[2]}) did not survive: review equivalent_mutants.json')
        counts = {o: sum(1 for v in executed.values() if v == o) for o in ('KILLED', 'INCOMPETENT', 'SURVIVED')}
        eq = len(survivors & set(listed))
        totals['executed'] += len(executed)
        totals['killed'] += counts['KILLED']
        totals['incompetent'] += counts['INCOMPETENT']
        totals['survived'] += counts['SURVIVED']
        totals['equivalent'] += eq
        lines.append(f"| {session} (`{module}`) | {len(files)} | {len(executed)} | {counts['KILLED']} | {counts['INCOMPETENT']} | "
                     f"{counts['SURVIVED']} | {eq} | {', '.join(f'L{k[2]} {k[0]}' for k in unexpected) or 'none'} |")

    t = totals
    detected = t['killed'] + t['incompetent']
    score_all = 100.0 * detected / t['executed'] if t['executed'] else 0.0
    denom = t['executed'] - t['equivalent']
    score_excl = 100.0 * detected / denom if denom else 0.0
    if t['executed'] != EXPECTED_TOTAL:
        problems.append(f"{t['executed']} mutants executed, expected {EXPECTED_TOTAL} for the pinned source")
    lines = ['# CI mutation gate', '', *lines, '',
             f"Mutation score over all executed mutants: {detected}/{t['executed']} = **{score_all:.1f}%**  ",
             f"Mutation score without the {t['equivalent']} reviewed equivalent mutants: {detected}/{denom} = **{score_excl:.1f}%** (gate: 100%)  ",
             f"Executed mutants: {t['executed']} (gate: {EXPECTED_TOTAL})", '']
    lines += ['## Result', ''] + ([f'- FAIL: {p}' for p in problems] or ['- PASS: every executed mutant was killed except the reviewed equivalent mutants'])
    text = '\n'.join(lines) + '\n'
    open(summary_path, 'w', encoding='utf-8', newline='\n').write(text)
    print(text)
    print('MUTATION GATE ' + ('FAILED' if problems else 'PASSED'))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
