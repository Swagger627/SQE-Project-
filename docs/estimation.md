# Three-point effort estimation

Version 1.0, 2026-11-21. All figures are **estimates in person-hours**, made before the work. PERT
expected effort is E = (O + 4M + P) / 6, and the standard deviation is σ = (P − O) / 6. Actual effort
is filled in from the effort log (§3) and compared at project completion (assignment §2).

## 1. Estimates per area

| ID | Work area | Owner | O | M | P | E | σ | Dependencies | Actual | Variance (A − E) | Explanation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EST-01 | Test management: plan, risk register, traceability, weekly reports, completion report | Shared (lead S2) | 12 | 18 | 30 | 19.0 | 3.0 | Phase 05A docs | PENDING | - | - |
| EST-02 | Static analysis: SonarQube scan and metrics; CFG and hand-calculated cyclomatic complexity | S1 | 6 | 10 | 18 | 10.7 | 2.0 | SonarQube image (about 1 GB, C: space) | PENDING | - | - |
| EST-03 | White-box unit tests: 100% statement and branch coverage of the validated inventory | S1 | 30 | 45 | 75 | 47.5 | 7.5 | Call-path validation; test image | PENDING | - | - |
| EST-04 | MCC tables, MC/DC pairs and their tests (critical module) | S1 | 6 | 10 | 16 | 10.3 | 1.7 | EST-03 | PENDING | - | - |
| EST-05 | Mutation: Cosmic Ray runs, 2 custom operators, ≥ 15 survivor analysis | S1 | 10 | 16 | 28 | 17.0 | 3.0 | EST-03; about 6 s per mutant | PENDING | - | - |
| EST-06 | GitHub Actions gate, documented-fix PR, blocked PR | S1 | 8 | 14 | 24 | 14.7 | 2.7 | EST-02 to EST-05; CI minutes | PENDING | - | - |
| EST-07 | OpenAPI spec, EP/BVA generator, regeneration after 2 constraint changes | S2 | 10 | 16 | 26 | 16.7 | 2.7 | FRs, BR-01 | PENDING | - | - |
| EST-08 | API and integration tests: EP, BVA, transitions, repeats, read-back, deterministic race test | S2 | 16 | 26 | 40 | 26.7 | 4.0 | EST-07; seed script | PENDING | - | - |
| EST-09 | Six use-case specifications and Playwright automation of all flows | S3 | 14 | 22 | 36 | 23.0 | 3.7 | Seed script; Chromium (about 0.3 GB) | PENDING | - | - |
| EST-10 | Usability and accessibility: task and keyboard tests, Lighthouse, axe, fix and re-run | S3 | 6 | 10 | 16 | 10.3 | 1.7 | EST-09 | PENDING | - | - |
| EST-11 | Defensive security: access matrix, ZAP passive scan, dependency audit | S3 | 8 | 12 | 20 | 12.7 | 2.0 | Roles seeded; ZAP install | PENDING | - | - |
| EST-12 | Performance (k6, 1 and 5 users, 2 runs each) and the recovery test | S3 | 8 | 12 | 20 | 12.7 | 2.0 | Stable stack; dedicated data | PENDING | - | - |
| EST-13 | Defect management: Issues, triage, 2 RCAs, Pareto | Shared (lead S3) | 6 | 10 | 16 | 10.3 | 1.7 | Test results | PENDING | - | - |
| EST-14 | Final PDF report, evidence links, viva preparation | Shared | 10 | 16 | 26 | 16.7 | 2.7 | All areas | PENDING | - | - |
| **Total** | | | **150** | **237** | **391** | **248.2** | | | | | |

**Expected effort by owner** (sum of E):

| Owner | Expected effort |
|---|---|
| S1 | 100.2 h |
| S2 | 43.3 h, plus 19.0 h leading EST-01 |
| S3 | 58.7 h, plus 10.3 h leading EST-13 |
| Shared | 16.7 h (EST-14) |

S1 carries the largest share because the white-box scope is large. This is recorded as project risk
PJ-03, and moving test-management leadership to S2 and S3 is its first control action.

**Assumptions behind the estimates:**
- The shared laptop allows only one heavy tool at a time.
- A full-migration test run takes about 2.5 minutes, and a `--nomigrations` run about 20 seconds
  (04B evidence `06` and `07`).
- Mutation takes about 6 s per mutant (04B evidence `cr-run-log.txt`).
- The scope is 59 provisional functions with total complexity about 253.

## 2. Work already completed (before this estimate)

| Phase | Work | Owner | Actual |
|---|---|---|---|
| 01–04C | Topic research, environment, baseline import, test environment | S1 | NOT RECORDED |
| 05A–05B | Requirements, rules, test basis, test-management documents | Shared (coordinated by S1) | NOT RECORDED |

Hours for these phases were not logged at the time, so none are reconstructed here.

## 3. Effort log (from 2026-11-21)

Add one row per working session. Actual effort per area is the sum of its rows.

| Date | Student | Area (EST-ID) | Hours | Activity / output |
|---|---|---|---|---|
| | | | | |
