# API coverage inventory (Phase 03)

Generated from `tests/team/api/generated/cases.json` (77 cases) and `12_junit_run6.xml`. Result = outcome of the executed test in that run.

## 1. Inputs, classes, boundaries and executed cases

| Method | Endpoint | Input | In | Valid classes | Invalid classes | 3-point BVA points | Cases | Passed | HTTP results expected | Read-back assertion | FR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PATCH | `/api/units/{id}/` | `all` | request | baseline | - | - | 1 | 1/1 | 200 | accepted: text + state read back; refused: all units unchanged | FR-01, FR-04 |
| PATCH | `/api/units/{id}/` | `id` | path | valid-reference | invalid-nonexistent, invalid-wrong-type | - | 3 | 3/3 | 200, 404 | accepted: text + state read back; refused: all units unchanged | FR-01, FR-04 |
| PATCH | `/api/units/{id}/` | `target` | body | - | omitted, null, wrong-type | item-count=0, item-count=1, item-count=2 | 6 | 6/6 | 200, 400 | accepted: text + state read back; refused: all units unchanged | FR-01, FR-02, FR-03 |
| PATCH | `/api/units/{id}/` | `target[0]` | body | valid-representative, lenient-integer-item | - | length-minLength-below=0, length-minLength-at=1, length-minLength-above=2, length-check-below=19, length-check-at=20, length-check-above=21, length-hard-below=1199, length-hard-at=1200, length-hard-above=1201 | 11 | 11/11 | 200, 400 | accepted: text + state read back; refused: all units unchanged | FR-01, FR-02, FR-03 |
| PATCH | `/api/units/{id}/` | `state` | body | enum-10, enum-20, lenient-numeric-string | enum-0, enum-11, enum-12, enum-30, enum-100, omitted, null, wrong-type, not-in-enum | - | 12 | 12/12 | 200, 400 | accepted: text + state read back; refused: all units unchanged | FR-04, FR-08, FR-09 |
| PATCH | `/api/units/{id}/` | `explanation` | body | omitted | provided-valid, null | - | 3 | 3/3 | 200, 400, 403 | accepted: text + state read back; refused: all units unchanged | FR-01 |
| PATCH | `/api/units/{id}/` | `labels` | body | omitted | provided-valid, null | - | 3 | 3/3 | 200, 400, 403 | accepted: text + state read back; refused: all units unchanged | FR-01 |
| PATCH | `/api/units/{id}/` | `extra_flags` | body | omitted | provided-valid, null | - | 3 | 3/3 | 200, 400, 403 | accepted: text + state read back; refused: all units unchanged | FR-06 |
| GET | `/api/units/{id}/` | `all` | request | baseline | - | - | 1 | 1/1 | 200 | text + state in the response; units unchanged | FR-07 |
| GET | `/api/units/{id}/` | `id` | path | valid-reference | invalid-nonexistent, invalid-wrong-type | - | 3 | 3/3 | 200, 404 | text + state in the response; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `all` | request | baseline | - | - | 1 | 1/1 | 200 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `project` | path | valid-reference | invalid-nonexistent | - | 2 | 2/2 | 200, 404 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `component` | path | valid-reference | invalid-nonexistent | - | 2 | 2/2 | 200, 404 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `language` | path | valid-reference | invalid-nonexistent | - | 2 | 2/2 | 200, 404 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `page` | query | omitted | wrong-type | min-below+max-below=0, min-at+max-at=1, min-above+max-above=2 | 5 | 5/5 | 200, 404 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `page_size` | query | omitted, wrong-type | - | min-below=0, min-at=1, min-above=2, max-below=999, max-at=1000, max-above=1001 | 8 | 8/8 | 200 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `q` | query | omitted, valid-state-filter-match, valid-state-filter-no-match | invalid-query-syntax | - | 4 | 4/4 | 200, 400 | count / page size; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `all` | request | baseline | - | - | 1 | 1/1 | 200 | status; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `project` | path | valid-reference | invalid-nonexistent | - | 2 | 2/2 | 200, 404 | status; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `component` | path | valid-reference | invalid-nonexistent | - | 2 | 2/2 | 200, 404 | status; units unchanged | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `language` | path | valid-reference | invalid-nonexistent | - | 2 | 2/2 | 200, 404 | status; units unchanged | FR-07 |

## 2. Coverage metrics (planned / executed / passed)

| Measure | Planned | Executed | Passed |
|---|---|---|---|
| Operations (endpoint + method) in the focused spec | 4 | 4 | 4 |
| Editor form POST (FR-12, HTTP level) | 1 | 1 | 1 |
| Inputs with generated cases | 21 | 21 | 21 |
| EP partitions (generated, excl. baselines) | 52 | 52 | 52 |
| BVA points (generated, 3 per boundary) | 21 | 21 | 21 |
| Decision-table rows DT-01..DT-04 | 34 | 34 | 34 |
| Allowed transitions T01..T14 | 14 | 14 | 14 |
| Disallowed transitions D01..D09 | 9 | 9 | 9 |
| Role checks (outcome depends on the acting user) | 36 | 36 | 36 |
| Workflow tests W1/W2 and FR-12 | 36 | 36 | 36 |

Disallowed transitions start from states 0, 10, 11, 20 and 30: every state reachable through W1/W2 has at least one. States 12 and 100 are set only by Weblate itself (see test_state_transitions.py).

## 3. Requirements with API evidence

| FR | API tests (incl. generated) | Passed | API level |
|---|---|---|---|
| FR-01 | 50 | 50 | all passed |
| FR-02 | 22 | 22 | all passed |
| FR-03 | 22 | 22 | all passed |
| FR-04 | 48 | 48 | all passed |
| FR-05 | 2 | 2 | all passed |
| FR-06 | 7 | 7 | all passed |
| FR-07 | 36 | 36 | all passed |
| FR-08 | 32 | 32 | all passed |
| FR-09 | 27 | 27 | all passed |
| FR-10 | 15 | 15 | all passed |
| FR-11 | 40 | 40 | all passed |
| FR-12 | 2 | 2 | all passed |

API level only: unit, browser and non-functional tests are still to run, so no requirement is FULLY VERIFIED yet (GQM-01).

Run totals from the JUnit file: 180 tests, 178 passed, 0 failed, 2 expected failures (strict xfail, defect candidate DC-01), 0 skipped.
