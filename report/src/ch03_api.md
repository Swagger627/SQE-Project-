# API testing overview (owner: Student 2, Mughees Hiader)

## 1. Objectives and endpoints

The API tests check every FR that is reachable over HTTP, with read-back of the stored text and state after every
request, for the roles translator, reviewer, non-member and anonymous. The endpoints under test are those used by
W1 and W2:

| Method | Endpoint | Used by | Purpose |
|---|---|---|---|
| `PATCH` | `/api/units/{id}/` | W1, W2 | save text and state (translate, approve, send back) |
| `GET` | `/api/units/{id}/` | W2, read-back | read a unit's text and state |
| `GET` | `/api/translations/{project}/{component}/{language}/units/` | W2, read-back | list and search units (`q`, `page`, `page_size`) |
| `PUT` | `/api/units/{id}/` | (documented full update) | probed for DC-01 |

Test modules (`tests/team/api/`): `test_w1_translate.py`, `test_w2_review.py`, `test_decision_tables.py`
(DT-01-DT-04), `test_state_transitions.py` (T01-T14, D01-D09), `test_fr12_stale_editor.py`,
`test_defect_candidates.py` (DC-01) and `test_generated_cases.py` (the 77 generated cases). Each test restores the
fixture (Section 1.5) and asserts both the HTTP answer and the stored state.

## 2. Equivalence partitioning and three-point boundary-value analysis

The boundaries come from BR-01: the quality-check limit N = 20 characters (the `max-length:20` flag of the fixture)
and the hard limit H = 10 × (N + 100) = 10 × 120 = 1,200 characters. A three-point BVA tests each boundary at
b − 1, b and b + 1:

| Boundary | Below (b − 1) | At (b) | Above (b + 1) | Expected |
|---|---|---|---|---|
| N = 20 | 19 → state 20 | 20 → state 20 | 21 → state 11 (Needs rewriting) | over N is stored but marked by the enforced check |
| H = 1,200 | 1,199 → state 11 | 1,200 → state 11 | 1,201 → 400 "Translation text too long!", unchanged | over H is refused |
| `target` item count (1 for a non-plural string) | 0 → refused | 1 → accepted | 2 → refused | plural count must match |
| `page_size` (1-1,000) | 0 → ignored (lenient, OBS-10) | 1, 1,000 → applied | 1,001 → clamped to 1,000 | documented lenient behaviour |

Equivalence classes (valid and invalid) for every input, including `state` (one partition per enum value plus
not-in-enum, wrong type, null, omitted), `target` (omitted, null, wrong type, item types) and the path `id`
(valid, non-existent, wrong type), are listed in the input inventory (Section 3.4) and the coverage inventory
(Section 3.3); every generated case is listed in Appendix B with its input, expected and actual result.

## 3. Test-data generator

`tests/team/api/generate_cases.py` (standard library only) reads the focused OpenAPI specification
`tests/team/api/openapi/sqe-units-api.json` (the units operations of Weblate's own schema, with `x-sqe-*`
extensions that record the rules the schema does not express: the check limit N, the hard-limit formula for H, the
state rules of BR-04, lenient inputs). For each input it changes one value at a time (every other input keeps its
valid value) and writes one case per equivalence class and boundary point with an ID, the request, the expected
result, the requirement and the rule. The output is deterministic, so a regenerated file can be compared with the
committed one: the generator produces **77 cases (21 BVA, 56 EP) over 21 inputs of 4 operations**, and a fresh
regeneration is identical to the committed `cases.json` (Figure 3.2).

**Regeneration for a changed specification (two-constraint demonstration).** A copy of the specification was
changed in two places: N from 20 to 30 (so H becomes 10 × 130 = 1,300) and state 12 made manually settable. The
regenerated case file differs exactly where expected: 6 boundary cases removed (19/20/21 and 1199/1200/1201), 6 added
(29/30/31 and 1299/1300/1301), and 1 case with a changed expectation (`state` = 12 now expected to be accepted); 70
cases are unchanged and the original specification's hash did not change. Run against the **unchanged**
application, the 7 affected cases gave 5 failures and 2 passes, exactly as predicted before the run (Figure 3.3).

## 4. Execution history (all runs kept)

| Run | Result | What it showed |
|---|---|---|
| 1 (hand-written tests only) | 91 passed, 2 failed | two wrong test assumptions (OBS-07 history check; an editor label), corrected |
| 2 | 44 passed, 1 failed, 126 errors | HTTP 429: the setup account exhausted the default rate limit (OBS-11); fixed by cheaper restores and an admin-only limit override |
| 3 | 160 passed, 10 failed | a generator bug (a stray `target[0]` key) fixed; guarded by GEN-03 |
| 4 | 170 passed | - |
| 5, 6 (final), 7 (review) | **178 passed, 2 xfailed (DC-01), 0 failed** | run 6 is the coverage basis; run 7 was Student 2's review re-run |
| CI (Phase 07-08) | 178 passed, 2 xfailed on every pull request and on `main` | the same suite runs in GitHub Actions (Chapter 8) |

The two expected failures are strict xfails of DC-01: they assert the documented behaviour of `PUT` and would turn
into a reported unexpected pass if Weblate fixed the defect.
