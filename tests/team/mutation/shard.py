"""Keep one CI shard of a Cosmic Ray session (standard library only).

    python shard.py <session.sqlite> <shard index, 0-based> <number of shards>

Run after `cosmic-ray init` and `cr-filter-lines`. The mutants still waiting for a result (those inside the line
filter) are sorted by their identity (operator, occurrence, start line, start column) and dealt out round-robin;
every mutant of another shard gets a SKIPPED result with the output 'other CI shard', so `cosmic-ray exec` runs
only this shard's mutants. `cosmic-ray init` is deterministic for the pinned source, so all shards see the same
mutants; tests/team/mutation/mutation_gate.py checks that the shards together executed every mutant exactly once.
"""

import sqlite3
import sys

KEY = 'operator_name, occurrence, start_pos_row, start_pos_col'


def main(db_path, index, count):
    db = sqlite3.connect(db_path)
    pending = sorted(db.execute(f"""select {KEY}, m.job_id from mutation_specs m
                                    where m.job_id not in (select job_id from work_results)"""))
    mine = [row[-1] for i, row in enumerate(pending) if i % count == index]
    other = [row[-1] for i, row in enumerate(pending) if i % count != index]
    db.executemany("insert into work_results (worker_outcome, output, test_outcome, diff, job_id) "
                   "values ('SKIPPED', 'other CI shard', NULL, NULL, ?)", [(j,) for j in other])
    db.commit()
    print(f'mutants inside the line filter: {len(pending)}; shard {index + 1}/{count} runs {len(mine)}')
    if not mine:
        sys.exit('this shard has no mutants: use fewer shards')


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
