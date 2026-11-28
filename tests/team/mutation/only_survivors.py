"""Restrict a fresh Cosmic Ray session to the mutants that survived an earlier run (mutation run 2).

    python only_survivors.py <earlier-session.sqlite> <new-session.sqlite>

A mutant is identified by (operator, occurrence, start line, start column) in the same module. Every other work
item of the new session gets a SKIPPED result, so `cosmic-ray exec` runs only the earlier survivors, now with the
added tests. Tests were only added between the runs, so mutants killed in run 1 stay killed.
"""

import sqlite3
import sys

KEY = 'operator_name, occurrence, start_pos_row, start_pos_col'


def main(old_db, new_db):
    old = sqlite3.connect(old_db)
    survivors = set(old.execute(f"""select {KEY} from mutation_specs m join work_results r on r.job_id = m.job_id
                                    where r.test_outcome = 'SURVIVED'"""))
    new = sqlite3.connect(new_db)
    keep, skip = [], []
    for row in new.execute(f'select job_id, {KEY} from mutation_specs'):
        (keep if tuple(row[1:]) in survivors else skip).append(row[0])
    new.executemany("insert or replace into work_results (worker_outcome, output, test_outcome, diff, job_id) "
                    "values ('SKIPPED', 'not a run-1 survivor', NULL, NULL, ?)", [(j,) for j in skip])
    new.commit()
    print(f'run-1 survivors: {len(survivors)}; matched in the new session: {len(keep)}; skipped: {len(skip)}')
    if len(keep) != len(survivors):
        sys.exit('not every survivor was found in the new session')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
