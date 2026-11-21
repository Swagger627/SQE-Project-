# Phase 06A evidence: API test foundation (Student 2 area), 2026-11-21

Every file is real command output copied from `out/api/` (ignored by Git). The only edits are
normalised line endings and removed terminal colour codes. No credentials are recorded: the tests
use HTTP Basic auth and never log headers, and passwords exist only in the ignored `local/` folder.

| File | What it shows |
|---|---|
| `00_env_inspection.txt` | Before any reset: compose project `inventree` from `local/inventree`, database bind-mounted in our project folder, only the public demo data (9 demo users, 4 demo groups, 28 builds, 0 SQE records). Safe to reset. |
| `01_full_reset.txt` | Documented full reset (`dev.delete-data` + `dev.setup-test -i`): 445 s. Schedules **0** before and **25** after the worker restart; worker healthy after about 20 s; API 200; 28 builds; 0 SQE groups. |
| `02_seed_run1.txt` | First seed on the fresh baseline: fixture state JSON, `FIXTURE AT BASELINE`, exit 0, 29.6 s |
| `03_seed_idempotency.txt` | Second seed: SQE record counts identical before and after (2 groups, 2 users, 2 parts, 1 BOM line, 1 location, 2 stock items, 2 builds, 2 build lines) |
| `04_test_run1.txt`, `junit_run1.xml`, `observations_run1.jsonl` | **Run 1: 6 passed, 2 failed.** Both failures were in our test code: it indexed `body['items'][0]`, but DRF returns per-item errors keyed by the string `"0"`. The recorded responses show the application returned the expected 400s and left the records unchanged. Kept unedited. |
| `05_test_run2.txt`, `junit_run2.xml`, `observations_run2.jsonl` | **Run 2 after fixing the assertions: 8 passed, 0 failed** (52.75 s), with request/response and read-back observations per test |
| `06_restore_and_repeat.txt` | State left by run 2 (1 allocation of 12, deliberately left by API-W1-08); restore to baseline; **run 3: 8 passed**; final restore and verify: `FIXTURE AT BASELINE` |
| `07_versions_resources.txt` | InvenTree 1.7.3 (API 570), test image Python 3.14.10, pytest 9.1.1, requests 2.34.2, Docker 29.8.0; container memory; host RAM (0.89 GB free) and disk |

## Commands

```powershell
./scripts/run_api_tests.ps1 health
./scripts/run_api_tests.ps1 seed      # 02, 03 (run twice)
./scripts/run_api_tests.ps1 test      # 04, 05, 06
./scripts/run_api_tests.ps1 restore
./scripts/run_api_tests.ps1 verify
```

The full reset in `01` follows [docs/environment.md](../../docs/environment.md#reset-to-the-demo-baseline).

## Shared-record read-back (from `observations_run2.jsonl`)

| Test | Result after the request |
|---|---|
| API-W1-03 viewer allocate → 403 | Line allocated 0 of 10; 0 allocation records; stock 100, allocated 0 (unchanged) |
| API-W1-05 quantity 0 → 400 | Unchanged (as above) |
| API-W1-06 quantity 101 → 400 | Unchanged (as above) |
| API-W1-07 manager allocates 4 → 201 | 1 record (4); line allocated 4; stock quantity still 100 with 4 allocated (reserved, not consumed) |
| API-W1-08 3 × allocate 4 → 201, 201, 201 | One merged record of 12; line allocated 12 against 10 required; stock 100 with 12 allocated (characterisation of DC-03) |
