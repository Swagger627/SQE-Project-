# Test design

**Status after Phase 03 (API level):** §1 DT-01 to DT-04, §3 transitions, and the §4/§5 inventories executed and
passed through the API (`tests/team/api/`; results `evidence/phase03/08_api_coverage.md`, run 6: 178 passed, 2
xfailed for DC-01). Test-ID mapping: API-DT0x-n = `test_api_dt0x_*[Rn…]` (DT-03 by cell, e.g. `[10-text]`);
API-ST-Txx/Dxx = `test_api_st_allowed[Txx]` / `test_api_st_disallowed[Dxx]`.

**Status after Phase 04 (unit level, white-box):** §2 MCC and MC/DC executed against the real source and passed
(BR-03: all 8 combinations and the pairs C1 R2↔R6, C2 R2↔R4, C3 R2↔R1; BR-02: 4 combinations and both pairs; F20: 6
combinations), `tests/team/whitebox/test_mcdc.py`. The planned UT-* IDs map to the white-box test classes listed
in traceability.md (for example UT-BR03-1…8 = `BR03MCC::test_mcc_R1…R8`). Results: docs/white-box-testing.md.

**Status after Phase 05 (browser level):** §6 use cases UC-01 to UC-06 executed in Playwright, all 30 flows passed
(docs/use-cases.md, docs/browser-testing.md §4). §7 security items executed in Phase 06: 30/30 access decisions matched the matrix
(docs/security-testing.md §2), including the two rows that were preliminary here (settings, delete).

Design artifacts for Phases 03-05; executed results are in the documents named in the status notes above.
*Preliminary* means a Phase 01B probe (`evidence/phase01b/`), not a formal test. States are written by code: 0 Empty, 10 Needs
editing, 11 Needs rewriting, 12 Needs checking, 20 Translated, 30 Approved, 100 Read-only. Fxx = function IDs
in [test-basis.md §5](test-basis.md#5-server-side-function-inventory-and-white-box-scope).

## 1. Decision tables

### DT-01 Approval (BR-02): requested state 30, unit has text, translation not read-only

| Rule | A: review enabled (F20) | B: `unit.review` role | Outcome | Test IDs |
|---|---|---|---|---|
| R1 | T | T | 200, state 30 | UT-BR02-1, API-DT01-1 |
| R2 | T | F | 400 "You do not have permission to approve translations.", unchanged | UT-BR02-2, API-DT01-2 |
| R3 | F | T | 400 "Translation reviews are turned off.", unchanged | UT-BR02-3, API-DT01-3 |
| R4 | F | F | 400 "Translation reviews are turned off.", unchanged | UT-BR02-4, API-DT01-4 |

### DT-02 Editing an approved unit (BR-03, F18 L845-854): edit is denied when C1 ∧ C2 ∧ ¬C3

| Rule | C1 `unit.approved` | C2 `enable_review` | C3 review role | Edit allowed? | API result for a text change |
|---|---|---|---|---|---|
| R1 | T | T | T | yes | 200 |
| R2 | T | T | F | **no** | 403 "Only reviewers can change approved strings…" |
| R3 | T | F | T | yes | 200 |
| R4 | T | F | F | yes | 200 (protection off when review is off) |
| R5 | F | T | T | yes | 200 |
| R6 | F | T | F | yes | 200 |
| R7 | F | F | T | yes | 200 |
| R8 | F | F | F | yes | 200 |

All 8 combinations are feasible. An approved unit keeps state 30 after review is turned off (seen in Phase 01B).
Test IDs: UT-BR03-1…8 (unit level, F18 called directly); API-DT02-1…8.

### DT-03 Text and state (BR-04), API `PATCH /api/units/{id}/` by a translator on an editable, non-approved unit

| State requested | Empty text `[""]` | Non-empty text |
|---|---|---|
| missing | 400 "This field may not be blank." (serializer) | 400 "Please provide both state and target…" |
| 0 | 200, cleared | 400 "Can not use empty state with non empty target" |
| 10 | 400 blank (serializer) | 200, state 10 |
| 11, 12 | 400 blank | 400 "This state cannot be set manually." |
| 20 | 400 blank | 200, state 20 (or 11 by BR-01) |
| 30 | 400 blank | 400 approval refused (BR-02 R2) |
| 100 | 400 blank | 400 "Invalid state" |
| not an enum value (5, -1, 31, "abc") | 400 with both `invalid_choice` (state) and blank (target) | 400 `invalid_choice` |

The "missing" row with empty text and the rows with blank text are set by the serializer before the view
(OBS-01). DRF reports every failing field, so a request with two invalid inputs returns two errors. Tests
therefore change one input at a time. Behind the API, the model normalises text and state on every save (F22
L2640-2643, BR-04 row 10), so even a direct call cannot store state 20 with empty text. Test IDs:
API-DT03-xx (one invalid value per test), UT-BR04-xx, UT-F22-NORM.

### DT-04 Length (BR-01), N = 20, H = 1200, requested state 20

| Rule | L ≤ N | N < L ≤ H | L > H | Enforced check on | Outcome |
|---|---|---|---|---|---|
| R1 | T | - | - | any | saved, state 20 |
| R2 | - | T | - | T | saved, **state 11**, failing check |
| R3 | - | T | - | F | saved, state 20, failing (dismissable) `max-length` check *(confirmed in Phase 03)* |
| R4 | - | - | T | any | **400** "Translation text too long!", unchanged |

Test IDs: UT-BR01-xx, API-DT04-1…4. R3 needs the component's enforced checks turned off (fixture reset restores it).

## 2. MCC and MC/DC (critical module `S/auth/permissions.py`, F18)

Decision D = C1 ∧ C2 ∧ ¬C3 ("deny edit"). Python evaluates it with short circuit.

**MCC.** All 8 input combinations of DT-02 (R1-R8) are planned. Under short circuit they produce 4 distinct
evaluations:
- C1 = F (R5-R8): C2 and C3 are not evaluated;
- C1 = T, C2 = F (R3, R4): C3 is not evaluated;
- C1 = T, C2 = T, C3 = T (R1);
- C1 = T, C2 = T, C3 = F (R2).

**MC/DC pairs** (each condition shown to change D on its own):

| Condition | Pair (D true ↔ D false) | Note |
|---|---|---|
| C1 | R2 (T,T,F → deny) ↔ R6 (F,T,F → allow) | only C1 differs |
| C2 | R2 ↔ R4 (T,F,F → allow) | only C2 differs |
| C3 | R2 ↔ R1 (T,T,T → allow) | only C3 differs |

The minimum MC/DC set is {R1, R2, R4, R6}: 4 tests for 3 conditions (N + 1).

**Short circuit.** In R6, C2 and C3 are not evaluated; in R4, C3 is not evaluated. The pairs are still valid
under *masking* MC/DC, because the conditions not evaluated cannot affect D. Each pair changes exactly one
input while D flips. The unit tests assert both the outcome (Allowed or Denied with its message) and, with
`unittest.mock` call checks on `check_unit_review`, whether C3 was evaluated.

**BR-02 (F17 with F20)**: approval allowed = A ∧ B. MC/DC set {R1, R2, R3} of DT-01:
- A is shown by R1 ↔ R3;
- B is shown by R1 ↔ R2.

**F20** `enable_review` = `project_review` ∧ (no workflow settings ∨ `workflow_settings.translation_review`). MCC
with project review {T, F} × workflow settings {none, on, off} is planned in UT-F20-xx.

## 3. State-transition model (W1/W2 on one unit)

Events: *save(text, s)* is an API PATCH or an editor save; *approve* = save with state 30; *send back* = save with state 10.

| ID | From | Event | Role | To | Kind | Preliminary evidence |
|---|---|---|---|---|---|---|
| T01 | 0 | save(text ≤ N, 20) | Translator, Reviewer | 20 | allowed | yes (API, UI) |
| T02 | 0 | save(text, 10) | Translator | 10 | allowed | yes (API) |
| T03 | 0 or 20 | save(N < L ≤ H, 20) | Translator | 11 | allowed (system-set by enforced check) | yes (API, UI) |
| T04 | 20 | approve | Reviewer | 30 | allowed (role-restricted) | yes (API, UI) |
| T05 | 20 | send back | Reviewer, Translator | 10 | allowed | yes (API) |
| T06 | 10 | save(text ≤ N, 20) | Translator | 20 | allowed | yes (API) |
| T07 | 30 | send back | Reviewer | 10 | allowed (role-restricted) | yes (UI) |
| T08 | 30 | save(text, 20) | Reviewer | 20 | allowed (role-restricted) | yes (API) |
| T09 | 30 | save(new text ≤ N, 30) | Reviewer | 30 | allowed (role-restricted) | yes (API) |
| T10 | 11 | save(text ≤ N, 20) | Translator | 20 | allowed | no |
| T11 | 20 | save("", 0) | Translator | 0 | allowed | yes (API) |
| T12 | 0 | approve(text) | Reviewer | 30 | allowed (role-restricted) | no |
| T13 | 20 or 30 | approve(N < L ≤ H) | Reviewer | 11 | allowed; system-set by the enforced check, although 30 was requested (OBS-02) | yes (API) |
| T14 | 30 | save("", 0) | Reviewer | 0 | allowed (role-restricted) | no |
| D01 | 0 | approve(text) | Translator | 0 (400) | **disallowed for the role** (BR-02) | no (seen from 20) |
| D02 | 0 | save(text, 0) | any | 0 (400) | **disallowed by Weblate** (BR-04) | yes |
| D03 | 10 | save(text, 11 or 12) | any | 10 (400) | disallowed by Weblate | no (seen from 0) |
| D04 | 11 | approve | Translator | 11 (400) | disallowed for the role | no |
| D05 | 20 | approve | Translator | 20 (400) | disallowed for the role | yes |
| D06 | 30 | save(text, 20) or send back | Translator | 30 (403) | disallowed for the role (BR-03) | yes |
| D07 | 30 | save(text, 11) | Reviewer | 30 (400) | disallowed by Weblate | no |
| D08 | 20 | approve with review off | Reviewer | 20 (400) | disallowed by configuration (BR-02) | yes |
| D09 | any | save(text, 100 or 5) | any | unchanged (400) | disallowed by Weblate | yes |

**Executed (Phase 03):** all 14 allowed transitions and all 9 disallowed ones passed through the API, each with a
read-back of text and state (`evidence/phase03/12_junit_run6.xml`: `test_api_st_allowed[T01…T14]` 14/14,
`test_api_st_disallowed[D01…D09]` 9/9). The "Preliminary evidence" column records only what Phase 01B had seen.

```mermaid
stateDiagram-v2
    direction LR
    S0: 0 Empty
    S10: 10 Needs editing
    S11: 11 Needs rewriting
    S20: 20 Translated / Waiting for review
    S30: 30 Approved
    [*] --> S0
    S0 --> S20: T01 save(text ≤ N, 20)
    S0 --> S10: T02 save(text, 10)
    S0 --> S11: T03 save(N < L ≤ H, 20)
    S20 --> S11: T03 save(N < L ≤ H, 20)
    S20 --> S30: T04 approve (Reviewer)
    S20 --> S10: T05 send back
    S10 --> S20: T06 save(text ≤ N, 20)
    S30 --> S10: T07 send back (Reviewer)
    S30 --> S20: T08 save(text, 20) (Reviewer)
    S30 --> S30: T09 save(new text, 30) (Reviewer)
    S11 --> S20: T10 save(text ≤ N, 20)
    S20 --> S0: T11 save("", 0)
    S0 --> S30: T12 approve(text) (Reviewer)
    S20 --> S11: T13 approve(N < L ≤ H)
    S30 --> S11: T13 approve(N < L ≤ H)
    S30 --> S0: T14 save("", 0) (Reviewer)
```

*Figure 3.1. State-transition model of one unit under W1/W2 (allowed transitions T01-T14; the refused D01-D09
leave the state unchanged and are listed in the table).*

States 12 (Needs checking) and 100 (Read-only) are set only by Weblate itself (source changes, read-only
flags), not by W1 or W2. They appear only as disallowed manual targets (D03, D09). Test IDs: API-ST-T01…T14 and
API-ST-D01…D09. Every disallowed case asserts that text and state are unchanged on read-back.

## 4. Boundary-value inventory (3-point)

| Input | Limit | Below / at / above | Expected |
|---|---|---|---|
| `target[0]` length vs N (flag `max-length:20`) | 20 | 19 / 20 / 21 | 20 / 20 / **11** |
| `target[0]` length vs H = 10·(N+100) | 1200 | 1199 / 1200 / 1201 | 11 / 11 / **400** |
| `target[0]` length vs empty | 1 | 0 / 1 / 2 | 400 (state 20) or cleared (state 0) / 20 / 20 |
| `target` item count (singular string) | 1 | 0 / 1 / 2 | 400 / 200 / 400 "Number of plurals does not match" *(confirmed)* |
| `state` neighbours of the allowed values | 0, 10, 20, 30 | -1/0/1 … 29/30/31 | only 0, 10, 20, 30 accepted; 11/12 manual refused (BR-04) |
| `page_size` (`GET …/units/`, `StandardPagination`, max 1000) | 1, 1000 | 0/1/2, 999/1000/1001 | all 200; 0 is ignored (default size), 1 and 2 limit the page, 1001 is clamped (OBS-10) *(confirmed)* |
| `page` (`GET …/units/`; 5 units, page size 50 → 1 page) | 1 (min = max) | 0 / 1 / 2 | 404 / 200 / 404 "Invalid page." *(confirmed)* |
| `id` path | ≥ 1, existing | 0 / existing / non-existing | 404 / 200 / 404 |

## 5. API input inventory (executed in Phase 03; the generator reads `tests/team/api/openapi/sqe-units-api.json`)

| Endpoint | Inputs (location: type) | Classes (EP) | Workflow |
|---|---|---|---|
| `PATCH /api/units/{id}/` | `id` (path: int); `target` (body: array of string); `state` (body: enum 0/10/11/12/20/30/100); `explanation` (body: string, source units only); `extra_flags` (body: string); `labels` (body: array of int, source units only) | valid / non-existing / non-integer id; text empty / ≤ N / N..H / > H, item count 0/1/2; every state value and non-enum values; source vs translation unit for explanation, labels and flags | W1, W2 |
| `GET /api/units/{id}/` | `id` (path) | existing, non-existing, non-integer; visible vs hidden (non-member) | W1, W2 read-back |
| `GET /api/translations/{project}/{component}/{language}/units/` | 3 path slugs; `page`, `page_size` (query: int); `q` (query: string, **not in the schema**, OBS-08) | valid and unknown slugs; page bounds; `q` for state filters (`state:translated`, `state:approved`) | W2 finds units to review |
| `GET /api/translations/{project}/{component}/{language}/` | 3 path slugs | valid, unknown | statistics read-back |
| Editor form `POST /translate/{project}/{component}/{language}/` | `target_0`, `review` (reviewer) or `fuzzy` (translator), hidden `contentsum`, `translationsum`, `initial_state` | covered by Playwright and the F07/F08 unit tests, not by the generator | W1, W2 (UI) |

The generator needs `x-` extensions for limits that the schema does not express (N, H, allowed manual states).
Two constraints will be changed for the regeneration demo (for example N = 20 → 30, and allowing state 12).

### 5.1 Execution screenshots (Phase 03 evidence, reproduced for the report on 2026-11-28)

Each command below ran live in its own Windows Terminal window on the test laptop, against the pinned Weblate
2026.11.2 fixture, and was captured full screen (1920×1080, not edited). The full text output of the same run is
next to each image (`.txt`). Two earlier capture attempts failed for environment reasons and are kept in
`evidence/phase03/screenshots/failed-attempts/`: the session-end restore commits every pending change separately
(about 1.3 s each), and with a few hundred changes after a full run the fixture's 120 s HTTP timeout ran out
(attempt 1 also ran beside a SonarQube analysis). The next runs then met Weblate's "Another repository operation
is already in progress" (HTTP 423). All 178 tests had passed in both attempts. The fixture's repository-commit
request now waits up to 1200 s (`scripts/sqe_fixture.py`); no test or assertion was changed.

![API test suite run](../evidence/phase03/screenshots/p03-01-api-suite-run.png)

*Figure 5.1. `./scripts/weblate.ps1 test-api`: the whole API suite (hand-written, decision-table, transition,
role and 77 generated cases): **178 passed, 2 xfailed (DC-01, strict), 0 failed, 0 errors**, the same result as
runs 5-7; fixture back at baseline afterwards.*

![Test-data generator](../evidence/phase03/screenshots/p03-02-generator.png)

*Figure 5.2. `python tests/team/api/generate_cases.py`: the generator rebuilds 77 cases (21 BVA, 56 EP) over 21
inputs of 4 operations from `openapi/sqe-units-api.json`; Git confirms the regenerated `cases.json` is identical
to the committed file.*

![Two-constraint regeneration demo](../evidence/phase03/screenshots/p03-03-constraint-demo.png)

*Figure 5.3. Two-constraint demonstration: the spec is changed (C1: N = 20 → 30, so the derived hard limit H = 10 × (N + 100) moves from 1200 to 1300;
C2: state 12 allowed), the cases are
regenerated, and the 7 affected cases run against the **unchanged** application: **5 failed and 2 passed, exactly
as predicted** (the new expectations do not match Weblate, which still uses N = 20, H = 1200 and refuses state 12: "This
state cannot be set manually").*

![DC-01 PUT on a translation unit](../evidence/phase03/screenshots/p03-04-dc01-put.png)

*Figure 5.4. Defect candidate DC-01: a full `PUT` on a translation unit cannot succeed (the serializer requires
`labels`, the view refuses them). The two strict-xfail tests document the defect candidate; the two passing tests show the
refused request changes nothing.*

![API coverage inventory](../evidence/phase03/screenshots/p03-05-api-coverage.png)

*Figure 5.5. End of the API coverage inventory (`evidence/phase03/08_api_coverage.md`, generated from the run-6
JUnit file): every FR-01..FR-12 has API tests and all passed; 180 tests, 178 passed, 2 expected failures.*

## 6. Use cases (2 per member; Playwright automates every flow)

| ID | Owner | Use case | Main flow | Alternative flows (≥ 2) | Exception flows (≥ 2) |
|---|---|---|---|---|---|
| UC-01 | Student 1 | Translate an untranslated string | Translator opens *Welcome*, enters text, saves; state 20 | A1 *Save and continue* to the next string; A2 tick *Needs editing* → state 10 | E1 text > 1200 → "Translation text too long!", unchanged; E2 empty text saved → string treated as untranslated (confirmed in Phase 05: stored "", state 0) |
| UC-02 | Student 1 | Correct a translation that was sent back | Translator opens a state-10 unit, edits, saves → 20 | A1 keep *Needs editing* ticked → stays 10; A2 identical text re-saved → no change | E1 over N → state 11 message; E2 the unit was approved meanwhile → stale-state error (FR-12) |
| UC-03 | Student 2 | Approve a translation | Reviewer opens a state-20 unit, selects *Approved*, saves → 30 | A1 edit the text while approving (≤ N); A2 approve via *Save and continue* | E1 review turned off → no *Approved* choice / refusal; E2 approving over-length text → stored as 11 (OBS-02) |
| UC-04 | Student 2 | Send a translation back for editing | Reviewer selects *Needs editing* on a state-20 unit → 10 | A1 from state 30 → 10; A2 from 30 → *Waiting for review* (20) | E1 the unit changed meanwhile → stale-state error; E2 text > 1200 while sending back → refused, unchanged |
| UC-05 | Student 3 | Try to change an approved string | Translator opens a state-30 unit → restriction message, save disabled | A1 reviewer edits the same unit → allowed; A2 review turned off → translator may edit | E1 forced POST from the translator → server refuses, unit unchanged; E2 anonymous user → no editor (sign-in) |
| UC-06 | Student 3 | Save an over-length translation and correct it | Translator enters 21 characters → saved as *Needs rewriting* with the message; corrects to ≤ 20 → 20 | A1 exactly 20 characters → 20; A2 keyboard-only completion (accessibility test) | E1 1201 characters → refused with error, unchanged; E2 session expired → save not stored; Weblate shows a "Permission Denied" page with a *Sign in* link (Phase 05, OBS-15) |

UC-06 is the assignment's usability task: a rejected value, an error that explains the fix, then success. UC-06
A2 is the keyboard test.

## 7. Role-access matrix (security; ≥ 4 decisions automated in Playwright)

| Action | Translator | Reviewer | Non-member (`sqe_outsider`) | Anonymous | Preliminary (API) |
|---|---|---|---|---|---|
| View the SQE translation | allow | allow | deny (404) | deny (404) | translator 200, reviewer 200, outsider 404, anonymous 404 (Phase 03) |
| Save a translation (state 20) | allow | allow | deny | deny (401) | 200, 200, -, 401 |
| Approve (state 30) | **deny** (400) | allow | deny | deny | 400 / 200 |
| Change an approved unit | **deny** (403) | allow | deny | deny | 403 / 200 |
| Change project settings (review switch) | deny (403) | deny (403) | deny | deny | 403 / 403 |
| Delete a unit | deny (403) | deny *(to confirm)* | deny | deny | translator 403 |

Planned Playwright access checks (PW-SEC-01…04 at minimum): translator approve (deny), translator change
approved (deny), reviewer approve (allow), anonymous open editor (deny). Each records role, action, expected,
observed and evidence.
