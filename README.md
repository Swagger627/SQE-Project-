# Software Quality Engineering and Automated Testing of InvenTree: Manufacturing Build Order Module

SE3002 Software Quality Engineering, Final Project, Fall 2026. Group of three students.

## System under test

| | |
|---|---|
| Application | [InvenTree](https://github.com/inventree/InvenTree), an open-source inventory and manufacturing management system (MIT license) |
| Version | Release `1.7.3`, commit `67229e49308256def6b01806a2ee0cd81f52a7dc` |
| Module | Manufacturing **Build Orders** |
| W1: Allocate stock | Allocate component stock items to the lines of an active build order |
| W2: Complete and finish | Complete the build outputs, then finish the build order, which consumes the allocated stock |
| Shared record | The build's stock allocations (`BuildItem`) and the allocated `StockItem` quantities. W1 creates them; W2 checks and consumes them. |

## Repository layout

| Path | Owner | Contents |
|---|---|---|
| `upstream/` | **Upstream (not our work)** | Unmodified InvenTree backend source pinned to the commit above, plus its manifest. See [upstream/BASELINE.md](upstream/BASELINE.md). |
| `scripts/` | Team | Our helper scripts (`verify_upstream.py`, `run_team_tests.ps1`, `run_api_tests.ps1`) |
| `docker/test/` | Team | Minimal test image (official 1.7.3 image plus test tools) |
| `tests/team/` | Team | **Our own tests**: `unit/` (Student 1), `api/` (Student 2: fixture, seed and API tests), `mutation/`. Upstream tests live under `upstream/` and earn no marks. |
| `docs/` | Team | Project documents: requirements, business rules, test basis, traceability, environment and the AI-use log. Further documents are added when written. |
| `evidence/` | Team | Curated evidence that is committed (reports and screenshots referenced by the final report). Temporary tool output goes to `out/`, which is ignored by Git. |
| `local/` | Not committed | Machine-specific scratch setup (Docker env, test accounts) |

## Team areas

| Student | Area |
|---|---|
| Student 1 | Static analysis (SonarQube), white-box unit testing, coverage, MCC and MC/DC, mutation testing, GitHub Actions |
| Student 2 | API and integration testing, EP and BVA, OpenAPI specification, test-data generator |
| Student 3 | Use cases, Playwright, usability and accessibility, defensive security, performance and recovery |
| Shared | Test plan, risk register, traceability, defect management, progress and completion reports, AI-use record |

## Current phase

**Phase 06B: W2 API integration (Student 2).** The baseline was imported in Phase 04A, and the test
environment was checked in Phase 04B (one feasibility test module, 2 tests; evidence in
`evidence/phase04b/`). The test basis (05A) and test management (05B/05C) are documented. Phase 06A
added a repeatable SQE fixture (roles, users, records) and 8 W1 API tests. Phase 06B adds 10 W2 API
tests (output completion, finish, stock consumption read-back, rejected finishes, over-allocation
options, role decisions) and a restore self-check; checkpoint 06B-C capped the archived fixture builds
(a known InvenTree limitation, see docs/environment.md §3) and audited the 20 role decisions. W1+W2: 18/18 passed (evidence in
`evidence/phase06a/` and `evidence/phase06b/`; commands in
[docs/environment.md](docs/environment.md#3-api-tests-and-test-data-student-2-area)).

| Document | Contents |
|---|---|
| [docs/requirements.md](docs/requirements.md) | Workflows W1 and W2, shared-data dependency, FR-01 to FR-12, roles and access matrix |
| [docs/business-rules.md](docs/business-rules.md) | BR-01 to BR-04 with source references; the compound decisions for MCC and MC/DC |
| [docs/test-basis.md](docs/test-basis.md) | Sources, validated behaviour, assumptions, defect candidates DC-01 to DC-04, scope |
| [docs/test-plan.md](docs/test-plan.md) | Test plan TP-SQE-001: strategy, environment, data, roles, schedule, entry, exit, suspension and resumption criteria |
| [docs/risk-register.md](docs/risk-register.md) | 10 product and 4 project risks on a 5×5 matrix; risk-based testing matrix |
| [docs/estimation.md](docs/estimation.md) | Three-point (PERT) estimates per area and the effort log |
| [docs/release-criteria.md](docs/release-criteria.md) | Release criteria RC-01 to RC-03 and the mandatory assessment gates G-01 to G-09 |
| [docs/progress-log.md](docs/progress-log.md) | GQM metrics (coverage, defect density, reopen rate) and weekly reports |
| [docs/traceability.md](docs/traceability.md) | Traceability matrix (FR, BR, risk, technique, tests) and the provisional 59-function inventory |
| [docs/environment.md](docs/environment.md) | How to run the application, reset it, and run our tests |

Phase 06C adds the OpenAPI-driven EP/BVA test-data generator ([docs/api-test-data-generation.md](docs/api-test-data-generation.md)):
184 generated cases from a focused spec, of which 55 (allocate and finish) drive real API tests.

Executed so far: 2 feasibility unit tests, 18 hand-written API tests (W1 and W2), 11 generator checks and
55 generated API cases. Requirements coverage
(GQM-01) is still **0/12 fully verified**: all 12 are partially tested, because
unit, browser, EP/BVA-generator and mutation tests are still to come. Everything else is PENDING.

## Verify the imported baseline

Requires Python 3 (standard library only):

```powershell
python scripts/verify_upstream.py
```

Expected result: `RESULT: PASS`, with 943 imported files verified and 1,417 files intentionally
excluded (`docs/` and `src/frontend/`). Add `--online` to also check the manifest against GitHub.
