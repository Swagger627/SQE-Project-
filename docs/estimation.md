# Effort estimation (three-point, PERT)

Expected effort E = (O + 4M + P) / 6 and standard deviation SD = (P − O) / 6, in hours (O optimistic, M most
likely, P pessimistic). The figures are the team's planning estimates from the assignment workload and the
Phase 02 feasibility review. E02 was raised from 23 to 33 expected hours when the audit enlarged the white-box scope
from 17 to 22 functions. **Actual hours are recorded only when someone logs them**; earlier phases have no
recorded actuals (NOT RECORDED). Totals are checked by `python scripts/check_docs.py`.

| ID | Work area | Owner | O | M | P | E | SD | Depends on | Actual | Variance | Explanation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E01 | Test management documents (Phase 02) | Shared | 6 | 10 | 16 | 10.33 | 1.67 | Phase 01 | NOT RECORDED | - | - |
| E02 | White-box test environment and unit tests (statement and branch coverage, 22 functions, about 229 V(G)) | Student 1 | 20 | 32 | 50 | 33.00 | 5.00 | E01 | - | - | - |
| E03 | CFG, cyclomatic complexity, MCC and MC/DC | Student 1 | 4 | 7 | 12 | 7.33 | 1.33 | E02 | - | - | - |
| E04 | SonarQube setup, analysis and metrics report | Student 1 | 3 | 6 | 12 | 6.50 | 1.50 | E02 | - | - | - |
| E05 | Mutation testing, 2 custom operators, 15+ surviving mutants | Student 1 | 8 | 14 | 24 | 14.67 | 2.67 | E02 | - | - | - |
| E06 | GitHub Actions quality gates, documented-fix PR, blocked PR | Student 1 | 6 | 10 | 18 | 10.67 | 2.00 | E02, E04, E05, E08 | - | - | - |
| E07 | OpenAPI specification, EP/BVA generator, constraint-change demo | Student 2 | 8 | 12 | 20 | 12.67 | 2.00 | E01 | - | - | - |
| E08 | Generated API tests, decision-table and state-transition API tests | Student 2 | 10 | 16 | 26 | 16.67 | 2.67 | E07 | - | - | - |
| E09 | Use cases UC-01, UC-02: specification and Playwright flows | Student 1 | 3 | 5 | 8 | 5.17 | 0.83 | E11 | - | - | - |
| E10 | Use cases UC-03, UC-04: specification and Playwright flows | Student 2 | 3 | 5 | 8 | 5.17 | 0.83 | E11 | - | - | - |
| E11 | Use cases UC-05, UC-06 and the Playwright setup | Student 3 | 5 | 8 | 14 | 8.50 | 1.50 | E01 | - | - | - |
| E12 | Usability and accessibility (Lighthouse, axe-core, keyboard test, one fixed screen) | Student 3 | 5 | 8 | 14 | 8.50 | 1.50 | E11 | - | - | - |
| E13 | Defensive security (Playwright access matrix, ZAP passive, pip-audit) | Student 3 | 6 | 9 | 16 | 9.67 | 1.67 | E11 | - | - | - |
| E14 | Performance (k6) and the recovery test | Student 3 | 6 | 10 | 16 | 10.33 | 1.67 | E01 | - | - | - |
| E15 | Defect management, RCA (2 × 5 Whys + fishbone), Pareto | Shared | 4 | 7 | 12 | 7.33 | 1.33 | E02-E14 | - | - | - |
| E16 | Weekly monitoring, completion report, final PDF and evidence audit | Shared | 6 | 10 | 16 | 10.33 | 1.67 | all | - | - | - |
| | **Total** | | | | | **176.83** | **8.37** (√ΣSD²) | | | | |

| Owner | Expected hours |
|---|---|
| Student 1 (Faseeh) | 77.33 |
| Student 2 (Mughees Hiader) | 34.50 |
| Student 3 | 37.00 |
| Shared (split three ways) | 28.00 |

Student 1's share is the largest because area 1 (static analysis, white-box, mutation, CI) carries 29 of the 120
marks. This is recorded as project risk PJ-05. Control action: Student 2 helps with E02 test cases for the
API-level functions (F02-F04) if E07 and E08 finish early.

Roughly 95% of outcomes fall below E + 2·SD ≈ 194 hours (a normal approximation; a planning estimate only).

## Effort log (actual hours; one row per work session)

| Date | Member | Area (E-ID) | Hours | Note |
|---|---|---|---|---|
| | | | | *No sessions logged yet. Phase 01 and 02 hours were not recorded.* |

## Schedule (PROVISIONAL: the submission date is not recorded in the brief we hold)

| Week | Dates | Planned work | Areas |
|---|---|---|---|
| 1 | 2026-11-23 to 2026-11-29 | Phase 01 (environment, baseline) and Phase 02 (this plan) | E01 |
| 2 | 2026-11-30 to 2026-12-06 | Test image; white-box tests started; OpenAPI spec and generator; use-case specs; Playwright setup | E02, E07, E09-E11 |
| 3 | 2026-12-07 to 2026-12-13 | White-box to 100%, CFG, MCC/MC/DC; generated API, DT and ST tests; Playwright flows; accessibility | E02, E03, E08, E09-E12 |
| 4 | 2026-12-14 to 2026-12-20 | SonarQube; mutation; security; k6 and recovery; defects and RCA | E04, E05, E13-E15 |
| 5 | 2026-12-21 to 2026-12-27 | CI gates (documented fix, blocked PR); completion report; PDF; evidence audit; viva rehearsal | E06, E15, E16 |
