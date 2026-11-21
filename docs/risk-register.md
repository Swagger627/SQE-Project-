# Risk register

Version 1.0, 2026-11-21. Owner: shared (coordinated by Student 1). Requirements:
[requirements.md](requirements.md). Rules: [business-rules.md](business-rules.md). Defect candidates
DC-01 to DC-04: [test-basis.md §7](test-basis.md#7-defect-candidates-not-requirements).

These are **risks**, not confirmed defects. Likelihood and impact are justified from the pinned
source, observed behaviour (labelled as in the test basis) or stated assumptions.

## 1. Scales and classification

| Score | Likelihood (L) | Impact (I) |
|---|---|---|
| 1 | Rare: no plausible trigger found in source or use | Negligible: cosmetic, no data effect |
| 2 | Unlikely: needs an unusual combination of inputs or timing | Minor: usability or slowness; workaround exists |
| 3 | Possible: plausible trigger, untested or complex code path | Moderate: wrong result that is visible and correctable |
| 4 | Likely: already observed, or a known weak path in source | Major: wrong stock or authorisation data; hard to detect |
| 5 | Almost certain: occurs in normal use | Severe: irreversible stock inconsistency or security breach |

**Risk score** = L × I. **Levels:** Low 1–4, Medium 5–9, High 10–15, Critical 16–25.

**Testing depth by level** (the assignment's mandatory obligations, such as 100% unit coverage of
in-scope logic, apply regardless of level; depth adds to them):

| Depth | Level | Required testing |
|---|---|---|
| D1 | Critical | Unit statement and branch coverage of the implementing functions; MCC and MC/DC for compound decisions; every EP class and 3-point BVA value; every allowed transition plus a disallowed one from each state; deterministic ordering or fault-injection tests; mutation including a business-rule custom operator; end-to-end main, alternative and exception flows |
| D2 | High | Unit statement and branch coverage; EP and BVA; decision table; API tests that read back the shared records; end-to-end main flow and key exception flow; mutation on the implementing lines |
| D3 | Medium | API positive and negative test per partition; unit coverage through the inventory; one targeted end-to-end or tool check |
| D4 | Low | Review and smoke test |

## 2. 5×5 matrix (current assessment)

| L \ I | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | | | | | |
| **4** | | | PJ-01 | PJ-03 | **PR-01** |
| **3** | | PR-09 | PR-06, PR-08 | PR-02, PR-07, PJ-02 | **PR-03** |
| **2** | | | PR-10 | PR-04, PJ-04 | PR-05 |
| **1** | | | | | |

## 3. Product risks

| ID | Description | Affected FR / BR / WF | Cause or trigger | Consequence | L | I | Score | Level |
|---|---|---|---|---|---|---|---|---|
| PR-01 | Conflicting finish and cancel (or hold) requests leave build status and stock consumption inconsistent | FR-11, FR-12 / BR-03 / W2 | Deferred targets keep the status unchanged while a task is queued, so both requests pass validation. Each task re-checks only its own target (`tasks.py` L288, L341). | A COMPLETE build with unconsumed stock, or a CANCELLED build with consumed stock. Completion is irreversible (`D/manufacturing/allocate.md` L12). | 4 | 5 | 20 | Critical |
| PR-02 | Allocation exceeds the available stock, or a valid boundary quantity is rejected | FR-02, FR-03 / BR-01 / W1 | Several code paths: the bulk context `_stock_item_allocated` (L969-975) versus `unallocated_quantity`; `bulk_create` bypasses the model check; decimal precision | Stock over-committed to builds; valid work blocked. Phase 04B mutant `!=` survived, so the boundary tests are still incomplete. | 3 | 4 | 12 | High |
| PR-03 | The finish decision accepts a build that should be rejected, or the overrides are applied wrongly (unallocated, incomplete, over-allocated) | FR-09, FR-10 / BR-02, BR-04 / W2 | Logic spread across 3 field validators and object `validate`; fields are checked before the state; CD-01 not yet exercised; the trim versus accept consumption difference | Wrong components consumed, permanently (completion cannot be reversed) | 3 | 5 | 15 | High |
| PR-04 | A sequential status change is allowed from a wrong state, or a valid one is refused | FR-08, FR-12 / BR-03 / W2 | The model allows finishing from PENDING/ON_HOLD but the API requires PRODUCTION; automatic issue on first output; the "already in this state" check | Builds re-opened or finished out of process. Upstream FSM rejections were seen working (PRELIMINARY, 02B-W2), so the likelihood is low. | 2 | 4 | 8 | Medium |
| PR-05 | A user without build *add* permission can allocate, complete, finish, hold or cancel | FR-06, FR-12 / all actions | Action endpoints rely on the POST-to-*add* mapping and a model queryset (`permissions.py` L21-25, L255-292); 5 of 10 matrix rows are unverified | Unauthorised changes to stock and builds. 7 of 7 checked decisions were correct (PRELIMINARY, 02B-R1), so the likelihood is low. | 2 | 5 | 10 | High |
| PR-06 | Repeated or duplicate submissions create duplicate records or consume twice | FR-01, FR-10, FR-11 / BR-04 / W1, W2 | Allocation merges by key and increases the quantity (16 against 8 seen, PRELIMINARY, DC-03); duplicate task delivery; retry after timeout | Over-reservation, or double consumption if a guard fails. Repeat finish was rejected (PRELIMINARY, 02B-W2). | 3 | 3 | 9 | Medium |
| PR-07 | A background-worker failure or delay leaves outputs incomplete, a finish pending, or a partial write | FR-07, FR-11 / BR-03 / W2 | Output completion and finish run as tasks; the worker went unhealthy after a reset (04B evidence `01`); a crash during `complete_allocations` | Builds stuck or half-processed; a retry may duplicate (recovery requirement) | 3 | 4 | 12 | High |
| PR-08 | An allocation is recorded against the wrong line or stock item, or the response misreports what was recorded | FR-01, FR-04, FR-05 / W1 | Substitute and variant matching (CD-02); tracked/untracked output rule (CD-05/06); consumable lines skipped silently with 201 (DC-02) | Wrong components reserved; the client believes stock was reserved when it was not | 3 | 3 | 9 | Medium |
| PR-09 | W1/W2 screens are not accessible or usable (labels, focus order, error guidance) | FR-01, FR-07, FR-09 (UI) | Third-party React UI not yet assessed; the rejection message must explain how to correct (assignment §3) | Keyboard and screen-reader users cannot complete the tasks; errors are unclear (see DC-04) | 3 | 2 | 6 | Medium |
| PR-10 | The allocation operation responds too slowly under concurrent use | FR-01 / W1 | Row locks (`select_for_update`, `models.py` L1565, L1632) and validation queries; one shared laptop | Slow allocation for 5 concurrent users. Single API calls returned in tens of milliseconds (PRELIMINARY, 02B), so the likelihood is low. | 2 | 3 | 6 | Medium |

| ID | Mitigation | Technique | Depth | Owner | Residual-risk evaluation |
|---|---|---|---|---|---|
| PR-01 | Deterministic test with `offload_task` patched to queue tasks, then run them in both orders; if confirmed, a documented-fix PR that re-checks active status in both tasks | State-transition and ordering tests (integration); recovery-style read-back; MC/DC on task re-check branches | D1 | S1 (unit/integration), S2 (API) | RC-02(a): 0 inconsistent end states over all ordering scenarios |
| PR-02 | Full partitions and 3-point boundaries on quantity at serializer and API level; read the stock and allocation back | EP, 3-point BVA, unit branch coverage, mutation incl. a boundary custom operator | D2 | S1, S2 | RC-01(b) pass rate; mutation survivors on L931/L977 = 0 killable |
| PR-03 | Decision tables for the three overrides × allocation state; MCC and MC/DC on CD-01, CD-03, CD-04; stock read-back for reject, trim and accept | Decision table, MCC, MC/DC, API tests, mutation | D2 (plus MCC as the critical module) | S1, S2 | RC-01(b); all MC/DC pairs demonstrated |
| PR-04 | Test every allowed transition and one disallowed transition from each state through the API | State-transition testing | D3 | S2 | All transition tests pass |
| PR-05 | Automated access matrix (10 actions × 2 roles) via API and Playwright; review the permission source | Role-based API and Playwright checks, source review, ZAP passive | D2 | S3 (S2 for API) | RC-02(c): 10/10 decisions as expected |
| PR-06 | Repeat each state-changing request; assert record counts and quantities | API repeated-request tests, read-back | D3 | S2 | 0 duplicate records, 0 double consumption |
| PR-07 | Fault injection with a test double before the write completes; restore, retry, assert the final state; worker restart in the reset procedure | Recovery test, integration | D2 | S3 | RC-03(b) |
| PR-08 | EP on stock-item type (exact part, substitute, variant, wrong part, consumable line, tracked with and without output) | EP, API read-back, unit branch coverage (CD-02, CD-05, CD-06) | D3 | S2, S1 | Partition tests pass; DC-02 triaged |
| PR-09 | Two Playwright task tests (one with a rejection and correction), keyboard test, Lighthouse and axe before and after a fix | Usability and accessibility tools | D3 | S3 | Issue counts before and after the fix |
| PR-10 | k6 at 1 and 5 users, 2 runs each, ≥ 60 s steady state | Performance testing | D3 | S3 | RC-03(a) |

## 4. Project risks

| ID | Description | Cause | Consequence | L | I | Score | Level | Mitigation | Owner | Residual evaluation |
|---|---|---|---|---|---|---|---|---|---|---|
| PJ-01 | Laptop resources insufficient for the tools | 15 GB RAM with about 0.9 GB free under load (04B evidence `08`); C: about 10.8 GB free with Docker's disk image on C: and growing | Failed or slow SonarQube, mutation and Docker runs; lost time | 4 | 3 | 12 | High | Run heavy tools one at a time with the app stack stopped; filter mutation to in-scope lines; consider moving Docker's disk to D: (user setting) | S1 | Free-space and RAM check in each weekly report |
| PJ-02 | CI cannot run the full quality gate | Private-repo Actions minutes are limited (check the billing page); mutation at about 6 s per mutant; SonarQube needs a service container | The PR gate is slow or exhausts minutes; the blocked-PR evidence is delayed | 3 | 4 | 12 | High | Line-filtered mutation in CI; cache dependencies; `--nomigrations` for unit runs; make the repo public only with approval | S1 | CI duration and minutes used, per week |
| PJ-03 | The white-box scope does not reach 100% coverage on schedule | 59 candidate functions, CC about 253; S1 holds about 100 of about 248 estimated hours ([estimation.md](estimation.md)) | Mandatory unit and MC/DC marks at risk; release on HOLD | 4 | 4 | 16 | Critical | Validate call paths first to remove non-path functions with justification; S2 leads test management, S3 leads defect management; weekly coverage tracking | S1 (all) | GQM-01 and coverage trend; estimate variance |
| PJ-04 | Contribution history or viva knowledge does not reflect individual ownership | One shared laptop with account switching; AI-assisted work | Commit attribution errors; marks deducted in the viva | 2 | 4 | 8 | Medium | Each student commits their own area with their own identity; AI-use log; each student re-runs and explains their tests before the viva | All | Commit authors checked per milestone |

## 5. Risk-based testing matrix

| Risk | FR | Technique | Test level | Depth | Planned evidence |
|---|---|---|---|---|---|
| PR-01 | FR-11, FR-12 | Deterministic ordering (patched `offload_task`), state transitions, stock read-back | Integration (pytest), API | D1 | Test report; DC-01 issue and RCA if confirmed; fix PR (fails before, passes after) |
| PR-03 | FR-09, FR-10 | Decision table, MCC, MC/DC (CD-01, CD-03, CD-04), EP | Unit, API | D2 + critical module | MCC/MC-DC tables, coverage JSON, API report with read-back |
| PR-02 | FR-02, FR-03 | EP, 3-point BVA from generated data, mutation (boundary custom operator) | Unit, API | D2 | Generator output, API report, Cosmic Ray report |
| PR-07 | FR-07, FR-11 | Fault injection with a test double; retry; duplicate check | Integration | D2 | Recovery test output |
| PR-05 | FR-06, FR-12 | Role-based API and Playwright checks; ZAP passive; source review | API, E2E | D2 | Access-matrix results table, ZAP report |
| PR-06 | FR-01, FR-10, FR-11 | Repeated-request tests with record counts | API | D3 | API report |
| PR-08 | FR-01, FR-04, FR-05 | EP on stock-item and line types | Unit, API | D3 | Coverage JSON, API report |
| PR-04 | FR-08, FR-12 | State-transition table (all allowed transitions + 1 disallowed per state) | API, unit | D3 | Transition test report |
| PR-09 | FR-01, FR-07, FR-09 | Playwright task and keyboard tests; Lighthouse; axe | E2E | D3 | Playwright, Lighthouse and axe reports, before and after |
| PR-10 | FR-01 | k6, 1 and 5 users, 2 runs each | Performance | D3 | k6 raw output and summary |

Planning a test does not mean it has passed. Results are recorded in
[traceability.md](traceability.md) and [progress-log.md](progress-log.md) only after execution.
