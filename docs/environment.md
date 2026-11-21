# Environment: running InvenTree and our tests

Tested on Windows 11 with Docker Desktop (WSL2 backend), 2026-11-21.

## 1. Application stack (for API, browser, security and performance tests)

We use upstream's own compose files from the pinned commit
(`upstream/InvenTree/contrib/container/docker-compose.yml`, `.env`, `Caddyfile`). The only change
is `INVENTREE_TAG=1.7.3` in `.env`. Keep a local working copy in `local/inventree/`, which Git
ignores, then run:

```powershell
New-Item -ItemType Directory -Force local/inventree
Copy-Item upstream/InvenTree/contrib/container/docker-compose.yml, upstream/InvenTree/contrib/container/.env, upstream/InvenTree/contrib/container/Caddyfile local/inventree/
(Get-Content local/inventree/.env) -replace '^INVENTREE_TAG=stable$', 'INVENTREE_TAG=1.7.3' | Set-Content local/inventree/.env
Set-Location local/inventree
docker compose pull
docker compose run --rm inventree-server invoke update            # migrations and static files
docker compose run --rm inventree-server invoke dev.setup-test -i # load the public demo dataset (branch 1.7.x)
docker compose up -d                                              # UI at http://localhost/web/
```

### Reset to the demo baseline

```powershell
docker compose run --rm inventree-server invoke dev.delete-data --force
docker compose run --rm inventree-server invoke dev.setup-test -i
docker compose restart inventree-worker   # REQUIRED: the flush deletes the worker's scheduled tasks
```

Why the restart is needed: the flush empties `django_q_schedule`, and schedules are only re-registered
when an InvenTree process starts. Without the restart, the heartbeat stops and the worker health
check turns unhealthy (seen in Phase 04B, and confirmed again in Phase 06A: 0 schedules after the
reload, 25 after the restart). Afterwards, re-create the SQE roles, users and records with
`./scripts/run_api_tests.ps1 seed` (section 3). A full reset took 109 to 445 s on this laptop.

**Docker Desktop will not start** ("Docker Desktop encountered an unexpected error",
`sailor-ingest.sock` or `engine.sock` cannot be accessed): stale socket files are left over from the
previous session. With Docker Desktop fully stopped, rename the folders
`%LOCALAPPDATA%\Docker\run` and `%LOCALAPPDATA%\docker-secrets-engine` (for example by adding
`.stale-<date>` to the name), then start Docker Desktop. Docker recreates both folders. This happened
on several days on this laptop.

## 2. Our tests (white-box, coverage, mutation)

The image `sqe-inventree-test:1.7.3` is built from `docker/test/Dockerfile`. It is the official
1.7.3 image, pinned by digest, plus pytest, pytest-django, coverage and Cosmic Ray. It uses an
isolated SQLite test database and never connects to the application stack above.

```powershell
docker build -t sqe-inventree-test:1.7.3 docker/test
./scripts/run_team_tests.ps1          # tests/team with statement + branch coverage
./scripts/run_team_tests.ps1 -Fast    # same, using --nomigrations
```

Coverage output goes to `out/coverage/` (`coverage.json` includes per-function figures).

What is pinned: the base image is pinned by digest, and pytest, pytest-django, coverage and Cosmic Ray
are pinned by version. Their transitive dependencies are resolved when the image is built. The exact
set used for our results is recorded in `evidence/phase04b/11_test_image_pip_freeze.txt`. Docker
Desktop gives each build a new image ID (because of build-provenance metadata) even when every layer
comes from cache, so compare the package list rather than the image ID.

## 3. API tests and test data (Student 2 area)

The API tests run against the application stack in section 1. They use the same test image, attached
to the stack's Docker network (`inventree_default`), and reach the app at
`http://inventree-server:8000`. Nothing is installed on Windows.

**One-time setup:** copy `tests/team/api/sqe-test.env.example` to `local/sqe-test.env` (ignored by
Git) and enter a superuser of the local test stack. The seed writes the generated test-user passwords
to `local/sqe-test-accounts.env` (ignored).

| Variable | Purpose |
|---|---|
| `SQE_ADMIN_USER`, `SQE_ADMIN_PASSWORD` | Superuser used only by the seed and restore steps (`local/sqe-test.env`) |
| `SQE_BASE_URL` | Set by the script to `http://inventree-server:8000` |
| `SQE_ACCOUNTS_FILE` | Where test-user passwords are kept (default `local/sqe-test-accounts.env`) |

```powershell
./scripts/run_api_tests.ps1 health    # containers and http://localhost/api/
./scripts/run_api_tests.ps1 seed      # create missing SQE roles, users and records, then restore (safe to repeat)
./scripts/run_api_tests.ps1 test      # tests/team/api -> out/api/junit.xml, out/api/observations.jsonl
./scripts/run_api_tests.ps1 restore   # back to the fixture baseline (no database reset)
./scripts/run_api_tests.ps1 verify    # prints the fixture state; exit code 1 if not at the baseline
./scripts/run_api_tests.ps1 selfcheck # drives BO9002 to issued, completed and cancelled (one at a time) and checks restore after each
```

**Generated EP/BVA test data (Phase 06C).** `python tests/team/api/generate_test_data.py` regenerates
`tests/team/api/generated/test_data.json` from `tests/team/api/openapi/sqe-build-api.json`; this runs on
Windows Python (standard library only) or in the test image. `./scripts/run_api_tests.ps1 test` runs it
together with the hand-written API tests (`test_generator.py` and `test_generated_data.py` are in the
same folder). The constraint-change demo is
`python tests/team/api/openapi/make_constraint_demo.py out/constraint-demo`. Details:
[api-test-data-generation.md](api-test-data-generation.md). The full API suite takes about 10 minutes
(the generated part about 7).

**Fixture baseline** (`tests/team/api/sqe_fixture.py`). All records are identified by the `SQE`
prefix and the `BO90xx` references:

| Record | Baseline |
|---|---|
| Roles | Groups "SQE Production Manager" (build: view, add, change) and "SQE Production Viewer" (build: view); both also part, stock and stock-location view |
| Users | `sqe_manager` and `sqe_viewer` |
| Parts | `SQE-ASM-001` (assembly) and `SQE-CMP-001` (untracked component); BOM: 2 × component per assembly |
| Stock | `SQE-CMP-001` batch `SQE-W1` = 100 and batch `SQE-W2` = 100, at "SQE Test Location" |
| Builds | `BO9001` (W1 tests) and `BO9002` (W2 tests), each 5 × assembly, PENDING, no outputs, no allocations (10 required) |
| Unrelated record (06C) | Part `SQE-CMP-099` (in no BOM) with stock batch `SQE-X` = 10: the "stock item of another part" class (FR-04); never successfully allocated |

**How tests stay independent.** Each W1 test restores `BO9001` and `SQE-W1`, and each W2 test
restores `BO9002` and `SQE-W2`, before it runs:
- the build's allocations are deleted and the stock is re-counted to 100;
- a fixture build that is no longer PENDING is cancelled (waiting for the deferred status) and then
  deleted, because the API only deletes CANCELLED builds;
- a **COMPLETE** build cannot be cancelled or deleted, so it is **archived**: renamed into
  `BO9500`–`BO9999` with the title "SQE archived fixture run";
- the build is then re-created.

Before changing anything, restore checks that the record is an SQE fixture record. The demo records are
never modified.

**Archived builds (a known limitation, contained).** Completed builds cannot be removed:
- the API deletes only CANCELLED builds (`build/api.py` L417-424);
- `status` is read-only;
- no state transition leaves COMPLETE.

Deleting them through Django admin was rejected: it bypasses that rule, cascade-deletes the consumption
records (`StockItem.consumed_by`, CASCADE) and orphans the outputs (`StockItem.build`, SET_NULL). So each
API suite run leaves **5** archived builds, plus their 5 outputs and 5 consumed stock splits. These do not
affect the tests, which only use BO9001 and BO9002.

Archives are **capped at 100** (`ARCHIVE_CAP` in `sqe_fixture.py`): `verify` prints the count, and once
the cap is reached restore stops with a message instead of growing further. Then run the full reset in
section 1 and `run_api_tests.ps1 seed`. Also do this before recording a performance baseline, so build
and stock list sizes are known. A separate disposable test database would avoid archives entirely, but
it needs a second database service (not set up; requires approval).

**Asynchronous W2 steps.** `complete/` returns 200 with a queued task, and `finish/` returns 201
before the deferred status changes. Tests poll the resulting state (bounded, 60 s timeout) before
the next step, and never send finish, cancel or hold requests that overlap (see DC-01).
