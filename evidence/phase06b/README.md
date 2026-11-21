# Phase 06B evidence: W2 API integration and shared records (Student 2 area), 2026-11-21

Every file is real command output copied from `out/phase06b/` (ignored by Git). Only line endings
and terminal colour codes were normalised. No credentials are recorded.

| File | What it shows |
|---|---|
| `01_restore_selfcheck.txt` | Restore validation on BO9002, one state at a time: **issued** (cancelled, deleted, re-created), **completed** (stock 90; archived as BO9500, re-created, stock re-counted to 100), **cancelled** (deleted, re-created). Baseline reached after each; exactly one BO9001 and one BO9002. `SELFCHECK PASS`. |
| `02_test_run1.txt`, `junit_run1.xml`, `observations_run1.jsonl` | Run 1: W1 + W2, **17 passed, 0 failed** (130 s) |
| `03_restore_repeat.txt` | Restore after run 1; **run 2: 17 passed**; restore; verify `FIXTURE AT BASELINE` |
| `04_test_run2.txt`, `junit_run2.xml`, `observations_run2.jsonl` | Full output of run 2 |
| `05_shared_record_summary.txt` | Shared-record read-backs extracted from run 2, plus SQE record counts |
| `06_test_run3.txt`, `junit_run3.xml`, `observations_run3.jsonl` | Run 3 after extending the role tests (viewer create-build and issue; manager create-build): **18 passed, 0 failed** (142 s); restore; verify at baseline |
| `07_restore_log_check.txt` | The restore log now reports removed allocations. Before this fix it said "nothing to change" while silently removing them; the behaviour itself is unchanged. |
| `08_restore_selfcheck_final.txt` | Self-check repeated with the final fixture code: `SELFCHECK PASS` |
| `09_versions_resources.txt` | InvenTree 1.7.3, test image versions, container memory, host RAM and disk, SQE record accumulation |

**Command:** `./scripts/run_api_tests.ps1 test`. The suite runs W1 and W2 together, and each test restores its own fixture first.

## W2 shared records (API-W2-01, run 2; run 3 identical)

| Point | Build status | Allocation records | Line allocated / required | Stock SQE-W2 (allocated) | Outputs |
|---|---|---|---|---|---|
| Start | PENDING (10) | none | 0 / 10 | 100 (0) | none |
| After W1 allocate 10 | PENDING | [10] | 10 / 10 | 100 (10) | none |
| After issue, output created and completed | PRODUCTION (20), completed 5 | [10] | 10 / 10 | 100 (10) | 5, completed, in stock |
| After finish (polled to COMPLETE) | COMPLETE (40) | none | 0 / 10 (consumed) | **90** (0) | 5, completed, in stock |

HTTP responses: allocate 201, issue 201, create-output 201, complete **200** (queued: `pending: true`),
finish 201. Each was followed by polling until the resulting state was confirmed.

## Negative and alternative cases (each read back; rejected requests changed nothing)

| Test | Request | Result |
|---|---|---|
| API-W2-02 | Finish again after COMPLETE | 400 `Build order must be in production state`; stock stays 90 |
| API-W2-03 | Finish from PENDING with `{}`, then with `accept_incomplete` | 400 on `accept_incomplete` first (field checks run first), then 400 `Build order must be in production state` |
| API-W2-04 | Finish with an output still in production | 400 `Build order has incomplete outputs` |
| API-W2-05 | 6 of 10 allocated: finish, then finish with `accept_unallocated` | 400 `Required stock has not been fully allocated`, then COMPLETE with stock **94** |
| API-W2-06 | 12 of 10 allocated: finish, then finish with `trim` | 400 `Some stock items have been overallocated`, then COMPLETE with stock **90** |
| API-W2-07 | 12 of 10 allocated: finish with `accept` | COMPLETE with stock **88** |

## Role decisions (run 3)

| Role | Action | Expected | Observed | Postcondition |
|---|---|---|---|---|
| Viewer | create build, issue, create output, complete output, finish, hold, cancel, delete | 403 | **403** for all 8 | BO9002 and stock unchanged; no build BO9098 created |
| Manager | hold / cancel | 201 / 201 | 201 (ON_HOLD) / 201 (then CANCELLED) | Status read back |
| Manager | delete (cancelled build) | 403 (no delete permission) | **403** | Build still exists (200) |
| Viewer | delete (cancelled build) | 403 | 403 | Build still exists |
| Manager | create build (setup) | 201 | 201 | BO9098 cleaned up by admin (cancel, then delete 204) |
| Manager | allocate, issue, create output, complete output, finish | 201/201/201/200/201 | As expected (API-W2-01) | See shared-record table |

## Fixture record accumulation (expected)

InvenTree does not allow deleting COMPLETE builds (`build/api.py` L417-424). Each test run therefore
leaves 5 completed SQE builds, archived as `BO95xx` with title "SQE archived fixture run", plus their
outputs and the consumed stock splits. After this phase there are 17 of each, and the 28 demo builds
are untouched. The full reset in `docs/environment.md` clears them. The archive range holds 500 builds.

## Checkpoint 06B-C review (`review_06bc/`)

| File | What it shows |
|---|---|
| `01_cap_check.txt` | New archive cap (100): simulating a reached cap makes restore stop with an explicit message **before** any data change (archived count 17 before and after) |
| `02_two_runs.txt` | Two consecutive W1+W2 runs: **18 passed** each; restore and `FIXTURE AT BASELINE` after each; archived count 17 → 22 → 27 (+5 per run, bounded by the cap). The in-loop SQL count query **failed** (PowerShell dropped the quotes around `"IPN"`); that error is kept. |
| `03_run1.txt`, `03_run2.txt`, `junit_run*.xml`, `observations_run*.jsonl` | Full pytest output, JUnit (18 tests, 0 failures, errors or skips each) and per-test observations |
| `04_counts_after_run2.txt` | Counts re-captured with correct quoting: 2 fixture builds, 2 SQE parts, 1 BOM line, 2 groups, 2 users (no duplicates); 28 demo builds untouched; 27 archived builds, outputs and consumed splits; stock SQE-W1 = SQE-W2 = 100; no stray BO9098 |
| `05a_audit_first_run_false_positive.txt` | First audit run: one FAIL, a false positive in our audit script (the local demo superuser password is the product name, so a substring search matched every mention of `inventree/inventree`). Kept unedited. |
| `05_role_and_evidence_audit.txt`, `audit06bc.py` | Refined audit: **20 distinct role decisions** (10 actions × 2 roles, none double-counted), all observed = expected; every evidence claim checked against saved files; no credentials; GQM-01 still 0/12 fully verified. `audit06bc.py` re-runs it (needs the ignored `local/` files for the credential check). |
