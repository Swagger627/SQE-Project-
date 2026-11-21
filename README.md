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
| `scripts/` | Team | Our helper scripts (`verify_upstream.py`, `run_team_tests.ps1`) |
| `docker/test/` | Team | Minimal test image (official 1.7.3 image plus test tools) |
| `tests/team/` | Team | **Our own tests**, created when testing starts. Upstream tests live under `upstream/` and earn no marks. |
| `docs/` | Team | Project documents (test plan, risk register, traceability and so on), added when written |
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

**Phase 04B: test environment check.** The pinned upstream backend has been imported and verified
(Phase 04A). A minimal test container and one feasibility test module (2 tests) have been run with
branch coverage, plus a one-line Cosmic Ray experiment. Results are in `evidence/phase04b/` and
setup steps in [docs/environment.md](docs/environment.md). The full unit-test suite has not been
written yet.

## Verify the imported baseline

Requires Python 3 (standard library only):

```powershell
python scripts/verify_upstream.py
```

Expected result: `RESULT: PASS`, with 943 imported files verified and 1,417 files intentionally
excluded (`docs/` and `src/frontend/`). Add `--online` to also check the manifest against GitHub.
