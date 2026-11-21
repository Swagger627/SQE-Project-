# Phase 04B evidence: test environment and toolchain check (2026-11-21)

Every file here is real command output, copied from `out/` (which Git ignores). Line endings
(and one byte-order mark) were normalised. The only other edits are the `#` header lines we wrote
to label each capture; the header of `11` was reworded because it originally printed the run date
as if it were the image creation date. Bulky raw outputs (coverage HTML, Cosmic Ray
session database and HTML report) stay in `out/` and can be regenerated with the commands below.

| File | What it shows |
|---|---|
| `01_before.txt` | Containers, worker health (unhealthy, failing streak 32), Docker disk, RAM and disk before this phase |
| `02_worker_after.txt` | Worker healthy after restarting only the worker: 25 schedules re-registered, heartbeat task succeeded, API 200, 28 builds intact |
| `03_disk_before_build.txt`, `05_disk_after_build.txt` | Disk before and after building the test image (C: 10.88 GB to 10.82 GB free) |
| `04_test_image_versions.txt` | Python 3.14.10, Django 5.2.17, pytest 9.1.1, pytest-django 4.14.0, coverage 7.17.0, parso 0.8.7, Cosmic Ray 8.9.0 |
| `06_test_run.txt` | `scripts/run_team_tests.ps1` with full migrations: **2 passed**, exit code 0, plus the coverage report (before upstream tests and migrations were removed from the report) |
| `07_test_run_fast.txt` | `scripts/run_team_tests.ps1 -Fast` (`--nomigrations`): **2 passed**, coverage report with the final scope. The exit code (0) was shown on the console but not saved in this file; see `10_review_rerun_fast.txt` for a recorded exit code. |
| `09_coverage_functions.txt` | Per-function statement and branch coverage for `BuildAllocationItemSerializer`, taken from the `coverage.json` of the `-Fast` run in `07` (generated 10:29:15 UTC). `validate`: 15/19 statements, 6/10 branches. The full-migration run in `06` shows the same totals for `serializers.py` (485 statements, 212 missed, 102 branches, 7 partial). |
| `10_review_rerun_fast.txt` | Phase 04C reproducibility re-check: image rebuilt from cache, then `-Fast` run: **2 passed, exit code 0**, same `serializers.py` coverage. The image ID changed (`f5e56ad2…` to `c11810f2…`) only because Docker Desktop attaches new build-provenance metadata on each build. The image creation time stayed at the original build (10:19:05 UTC), so the layers came from cache. |
| `11_test_image_pip_freeze.txt` | Exact installed Python packages in the test image (recorded because pip pins only the direct test tools; transitive dependencies are resolved at build time) |
| `cr-run-log.txt` | Cosmic Ray: baseline OK, 599 candidate mutants in the file, 8 kept by the line filter, executed in 46 s |
| `cr-line977-outcomes.txt` | Per-mutant results for line 977 (`if quantity > q:`): **7 killed, 1 survived (`!=`), score 87.5%** |
| `08_after.txt` | Containers, Docker disk, RAM and disk after this phase |

## Worker health cause (established)

`invoke dev.delete-data` (Django `flush`) emptied `django_q_schedule` (0 rows), so the scheduled
`InvenTree.tasks.heartbeat` stopped running. Its heartbeat file then went stale and the health check
failed. Schedules are only registered when an InvenTree process starts
(`InvenTree/apps.py`, `start_background_tasks`). Restarting only `inventree-worker` re-created 25
schedules, and the worker was healthy within about 20 s.

## Commands used

```powershell
docker compose restart inventree-worker          # in local/inventree (pinned upstream compose)
docker build -t sqe-inventree-test:1.7.3 docker/test
./scripts/run_team_tests.ps1                     # evidence run (full migrations)
./scripts/run_team_tests.ps1 -Fast               # quick run (--nomigrations)
```

Mutation experiment (inside the test container, on a throw-away copy of the read-only mounted repository):

```sh
cosmic-ray baseline tests/team/mutation/cosmic-ray.feasibility.toml
cosmic-ray init     tests/team/mutation/cosmic-ray.feasibility.toml session.sqlite
cr-filter-lines --config tests/team/mutation/cosmic-ray.feasibility.toml session.sqlite
cosmic-ray exec     tests/team/mutation/cosmic-ray.feasibility.toml session.sqlite
```

The score covers only the 8 executed mutants. `cr-report` also counts the 591 jobs skipped by the
line filter, so its percentages are not used.
