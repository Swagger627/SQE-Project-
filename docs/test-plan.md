# Test plan: InvenTree 1.7.3 Build Orders

## A. Identification

| Item | Value |
|---|---|
| Plan ID | TP-SQE-001 |
| Version | 1.0 (2026-11-21) |
| Status | Draft for team approval; kept up to date as required by the assignment |
| Authors | Shared test management, coordinated by Student 1 |
| Related documents | [requirements](requirements.md), [business rules](business-rules.md), [test basis](test-basis.md), [risk register](risk-register.md), [estimation](estimation.md), [release criteria](release-criteria.md), [progress log](progress-log.md), [traceability](traceability.md), [environment](environment.md) |

## B. Introduction and objectives

This plan defines how we verify two connected Build Order workflows of InvenTree 1.7.3 against the
assignment (SE3002 Final Project). Objectives:
1. Verify FR-01 to FR-12 and BR-01 to BR-04.
2. Concentrate effort on the highest risks (PR-01, PR-03, PR-02).
3. Meet the mandatory gates G-01 to G-09.
4. Produce real, reproducible evidence and a release-or-hold decision against RC-01 to RC-03.

## C. Application under test

InvenTree 1.7.3, commit `67229e49308256def6b01806a2ee0cd81f52a7dc` (MIT), Manufacturing Build Order
module.
- **W1:** allocate stock to a build order.
- **W2:** complete build outputs and finish the build order.

Details: [test-basis.md §1](test-basis.md#1-system-under-test).

## D. Scope

- **Included:**
  - W1 and W2 through the API and UI.
  - All server-side business logic they execute: the provisional 59-function inventory, confirmed
    by call-path validation before coverage is claimed.
  - The issue, hold and cancel transitions needed for BR-03.
  - The two roles.
  - The quality attributes required by the assignment.
- **Excluded,** with justifications in [test-basis.md §9](test-basis.md#9-scope): other modules,
  auto-allocate, unallocate, consume, scrap and delete outputs, setup data creation (except as
  fixtures), new features, production deployment and real data.
- **Shared-record dependency:** W1 creates and increases `BuildItem` allocations. W2 reads them
  (BR-02, BR-04), consumes the referenced `StockItem` quantities, and deletes them. Every W2 test
  reads back stock quantities and allocation counts.

## E. Test strategy

| Technique | Applied to | Level / tool | Owner |
|---|---|---|---|
| Static analysis | Whole backend for metrics; `build` app analysed in depth; CFG and hand-calculated cyclomatic complexity for `BuildAllocationItemSerializer.validate` (F48), compared with SonarQube | SonarQube Community + `sonar-scanner` 8.1 | S1 |
| White-box unit testing | Validated inventory functions, isolated SQLite DB | pytest 9.1.1, pytest-django 4.14.0 in `sqe-inventree-test:1.7.3` | S1 |
| Statement and branch coverage | Same; per-function figures from `coverage.json` | coverage.py 7.17.0 (`branch = True`) | S1 |
| MCC and MC/DC | CD-01 (BR-02) as the critical decision, plus CD-03 and CD-04 | Tables, then unit tests | S1 |
| Equivalence partitioning | Every W1/W2 input (`quantity`, `stock_item`, `build_line`, `output`, `location`, override flags, `accept_overallocated` choice); one invalid value per test | Unit and API | S1, S2 |
| 3-point BVA | BR-01 limits (0 and available, step 0.00001); output quantity limits (`models.py` L1461-1469) | Unit and API, from generated data | S1, S2 |
| Decision tables | BR-02/FR-09 (allocation state × override flags), BR-04 (over-allocated × reject/accept/trim) | Unit and API | S1, S2 |
| State-transition testing | BR-03: every allowed transition plus ≥ 1 disallowed transition from each state | API (and unit) | S2 |
| API and integration | FR-01 to FR-12, rejections, repeats, read-back, deterministic race test (PR-01) | pytest + Requests against the stack; pytest-django for the race test | S2 (race test with S1) |
| OpenAPI test data | Our spec for the 7 endpoints → generator → EP classes and BVA values used by the API tests; 2 constraint changes regenerated | Spec in YAML; Python generator | S2 |
| Use-case testing | 6 use cases (2 per member), each with ≥ 2 alternative and ≥ 2 exception flows | Playwright (Chromium) | S3 (S1 and S2 each specify 2) |
| Mutation testing | Validated inventory lines in `build/serializers.py` and `build/models.py`; 2 custom operators | Cosmic Ray 8.9.0 with `cr-filter-lines` | S1 |
| CI quality gates | Every PR: SonarQube, all team tests, mutation; merge blocked on failure | GitHub Actions | S1 |
| Accessibility and usability | Allocation screen and build completion screen | Playwright task and keyboard tests, Lighthouse, @axe-core/playwright | S3 |
| Defensive security | Access matrix (10 actions × 2 roles), session cookie and role checks, dependency audit | Playwright, OWASP ZAP passive, pip-audit | S3 |
| Performance | `POST …/allocate/` at 1 and 5 users, 2 runs each, ≥ 60 s steady state | k6 OSS | S3 |
| Recovery | A state-changing operation with a dependency failing before the write completes | pytest with a test double | S3 |

## F. Risk-based approach

Risk level sets the depth (D1 to D4) and the techniques: see
[risk-register.md §1 and §5](risk-register.md#5-risk-based-testing-matrix).
- **Critical (PR-01, PJ-03):** full depth, and the work starts first: the deterministic race test
  and call-path validation in week 2.
- **High (PR-02, PR-03, PR-05, PR-07):** decision tables, MC/DC, BVA and read-back.
- **Medium:** partition-level API tests.

Mandatory gates apply regardless of risk.

## G. Test environment

- **Hardware:** one Windows 11 laptop, 15 GB RAM, Docker Desktop (WSL2).
- **Application:** the upstream compose stack with `INVENTREE_TAG=1.7.3` (Postgres 17, Redis 7,
  server, worker, Caddy) at `http://localhost`.
- **Unit and mutation:** `sqe-inventree-test:1.7.3`, using a disposable SQLite test database.
- **Source:** the pinned baseline, verified by `scripts/verify_upstream.py`.
- **Test accounts:**
  - the demo-dataset accounts (`admin`, `allaccess`, `reader`);
  - the two project roles (SQE Production Manager and SQE Production Viewer), with generated
    passwords stored only in the ignored `local/` folder.
- **Tools still to install:**
  - Playwright Chromium (browser path on D:).
  - The SonarQube image.
  - ZAP (Windows install on D: preferred).
  - k6 is already installed.

Setup and reset: [environment.md](environment.md). Constraints:
[test-basis.md §8](test-basis.md#8-test-environment-constraints).

## H. Test data strategy

| Aspect | Approach |
|---|---|
| Seeding | The demo dataset (public, synthetic) as the UI and performance baseline. A **seed script** (to be written in week 2, committed under `scripts/`) creates the two role groups, the two users, and dedicated `SQE-` prefixed parts, BOMs, stock and builds for API, performance and recovery tests. |
| Isolation | Unit tests create their own records in pytest-django's throw-away database. API tests use their own `SQE-` records and never modify demo records they rely on. Performance uses a dedicated large stock item. |
| Reset | `invoke dev.delete-data --force`, then `invoke dev.setup-test -i`, then `docker compose restart inventree-worker`, then the seed script ([environment.md](environment.md#reset-to-the-demo-baseline)). |
| Partitions and boundaries | From BR-01 to BR-04: valid and invalid classes per input (one invalid value per test); boundaries at 0 and `available` with step 0.00001 (5 decimal places) |
| Generated data | The generator reads our OpenAPI spec and writes deterministic EP and BVA values (no random seed) to a committed file. The API tests read that file. Regeneration after a spec change is shown in the viva. |
| Privacy | Synthetic data only. No real people, customers or credentials in Git. |

## I. Responsibilities

| Student | Owns (examined on) | Also contributes |
|---|---|---|
| Student 1 | SonarQube and cyclomatic complexity, white-box unit tests, coverage, MCC and MC/DC, mutation, CI gate | Deterministic race test (with S2); 2 use-case specifications |
| Student 2 | OpenAPI spec, test-data generator, API and integration tests (EP, BVA, transitions, repeats) | Leads test management (EST-01); 2 use-case specifications |
| Student 3 | Use cases and Playwright, usability and accessibility, defensive security, performance, recovery | Leads defect management (EST-13) |
| Shared | Test plan, risk register, traceability, defects and RCA, weekly GQM reports, completion report, AI-use record | Every member commits their own work under their own identity |

## J. Schedule and milestones

**PROVISIONAL SCHEDULE.** The final submission date is not stated in the assignment PDF and must be
confirmed (see the progress log). Until then, this 5-week schedule is provisional and will be
re-planned under change control (§Q). Week 1 is Monday 2026-11-16 to Sunday 2026-11-22.

| Week | Dates | Planned work | Milestone |
|---|---|---|---|
| 1 | 16–22 Nov | Topic, environment, baseline, test basis, this plan | M1: repository registered (assignment: within 5 days of the announcement; *to confirm*); M2: test basis and plan approved |
| 2 | 23–29 Nov | Call-path validation; seed script; W1 unit tests; deterministic race test; OpenAPI spec and generator; use-case specifications; SonarQube baseline scan | M3: W1 unit and spec ready |
| 3 | 30 Nov–6 Dec | W2 unit tests and MCC/MC-DC; API tests; Playwright flows; defects logged | M4: all functional tests automated |
| 4 | 7–13 Dec | Mutation and custom operators; CI gate, fix PR and blocked PR; accessibility, security, performance, recovery; regeneration demo | M5: gates in place, non-functional done |
| 5 | 14–20 Dec | RCAs, Pareto, completion report, PDF, viva rehearsal | M6: release or hold decision; submission |

## K. Entry criteria

| ID | Criterion |
|---|---|
| EN-01 | `scripts/verify_upstream.py` gives PASS (or only the documented intentional changes) |
| EN-02 | App stack: 5 of 5 containers healthy, including the worker; `GET /api/` returns 200 |
| EN-03 | The test image builds from `docker/test/Dockerfile`, and `scripts/run_team_tests.ps1 -Fast` passes the existing tests |
| EN-04 | Data reset done (including the worker restart) and the roles seeded |
| EN-05 | The FRs and BRs for the item under test are approved and traced |
| EN-06 | Before heavy runs (SonarQube, full mutation): C: ≥ 5 GB free and ≥ 2 GB RAM free, with the app stack stopped if needed |

## L. Exit criteria

- **The three measurable release criteria** in [release-criteria.md](release-criteria.md):
  - RC-01: functional correctness, tied to PR-03 and PR-02.
  - RC-02: data consistency and authorisation, tied to PR-01.
  - RC-03: performance and recovery.
- **Per level:**
  - unit: G-01 and G-02;
  - API: G-06;
  - browser: G-07;
  - non-functional: G-08;
  - mutation and CI: G-03 to G-05.
- **The completion report:** tested and not tested, deviations, open defects, residual risk per
  risk, and the release or hold recommendation.

## M. Suspension criteria

| ID | Suspend the affected testing when… |
|---|---|
| SU-01 | Baseline verification fails unexpectedly (an undocumented upstream change) |
| SU-02 | The app stack or worker stays unhealthy for 30 minutes after the documented restart |
| SU-03 | A blocking defect prevents more than 50% of the planned tests in an area |
| SU-04 | C: free space drops below 3 GB, or the Docker engine fails to start |
| SU-05 | GitHub Actions minutes are exhausted, or Actions is unavailable |
| SU-06 | Test data is inconsistent after a reset (for example the demo build count is not 28) |

## N. Resumption criteria

| ID | Resume when… |
|---|---|
| RE-01 | The baseline is restored from Git and verification gives PASS |
| RE-02 | The stack is healthy (5 of 5) and an API smoke check passes |
| RE-03 | The defect is fixed, or a workaround is agreed and logged in the issue |
| RE-04 | ≥ 5 GB is free on C: (own images pruned, or Docker's disk moved by the user) and Docker starts |
| RE-05 | Minutes are available again or the repository is public (only with approval); meanwhile the gate jobs run locally with the results recorded |
| RE-06 | A full reset and seed have been re-run and the smoke checks pass |

## O. Risks, assumptions and dependencies

- **Risks:** see the [risk register](risk-register.md). The project risks are PJ-01 (resources),
  PJ-02 (CI limits), PJ-03 (white-box scope) and PJ-04 (attribution and viva).
- **Assumptions:** A-01 to A-06 in [test-basis.md §6](test-basis.md#6-assumptions-and-justifications).
- **Dependencies:**
  - Docker Desktop. Known startup issue: leftover socket files, fixed by renaming the
    `%LOCALAPPDATA%\Docker\run` folder.
  - Internet access for image and tool downloads.
  - The GitHub account of each student.
  - The deterministic race test before DC-01 is triaged.
  - The OpenAPI spec before the API tests.
  - The validated inventory before the coverage claims.

## P. Deliverables and evidence

| Deliverable | Location |
|---|---|
| Test-management documents | `docs/` (this plan, risk register, estimation, release criteria, progress log, traceability) |
| Team tests | `tests/team/` (`unit/`, `api/`, `e2e/`, `perf/`, `mutation/`, created as needed) |
| Generator and OpenAPI spec | `tests/team/` (location fixed when created) |
| Curated evidence | `evidence/<phase or area>/`: real outputs only, each folder indexed by a README |
| CI | `.github/workflows/` |
| Defects | GitHub Issues with severity, priority, status and triage decision |
| Final package | PDF report and repository ZIP including `.git` (assignment §6) |

Evidence rules:
- Results are never typed by hand or reconstructed.
- Raw outputs are kept in `out/` and curated copies are committed.
- Results for planned tests stay PENDING until executed.

## Q. Change control

1. Changes to scope, FRs, BRs, risks or criteria are made through a pull request. The PR updates the
   affected documents, the traceability matrix and the AI-use log, and increases this plan's version.
2. Upstream code changes are allowed only through a pull request that records the change under
   "Intentional changes" in `upstream/BASELINE.md`. The verify script must then report exactly those
   files as ALTERED.
3. Every change runs the CI gate. A gate failure blocks the merge.
4. **Viva live task:** before making a business-rule or spec change, record which tests and gates we
   predict will fail. Then make the change and compare the actual result with the prediction.
