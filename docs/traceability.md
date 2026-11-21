# Requirements traceability

Updated in Phase 05B (risks and planned verification), Phase 06A (W1 API tests) and Phase 06B (W2 API tests). Function IDs `Fxx` refer to the
inventory in §3, which is **provisional until call-path validation**. Risk IDs are defined in the
[risk register](risk-register.md). Test IDs are assigned when tests are designed: **TBD** means not
yet designed. Executed so far: the Phase 04B feasibility unit tests, the Phase 06A API tests API-W1-01 to API-W1-08
(`tests/team/api/test_w1_allocation_api.py`; evidence `evidence/phase06a/`) and the Phase 06B API tests
API-W2-01 to API-W2-07 and API-W2-R1 to API-W2-R3 (`tests/team/api/test_w2_completion_api.py`; evidence
`evidence/phase06b/`; re-run twice at checkpoint 06B-C, 18/18 each, `evidence/phase06b/review_06bc/`) and the Phase 06C generated tests (`tests/team/api/test_generated_data.py`, 55 cases from
`tests/team/api/generated/test_data.json`; evidence `evidence/phase06c/`).
The 20 role decisions (10 actions × 2 roles) were audited from the saved observations and none is
double-counted. Requirements coverage is **not** claimed: GQM-01 = **0/12 FULLY VERIFIED**;
12/12 PARTIALLY TESTED; 0/12 NOT TESTED.

Result statuses:
- **NOT TESTED**: no team test has been executed. A PRELIMINARY Phase 02B observation does not count as a test.
- **PARTIALLY TESTED**: some planned mandatory tests have run and passed, but not all of the techniques and levels in the row.
- **FULLY VERIFIED**: every planned mandatory test in the row has run and passed.

Only FULLY VERIFIED counts towards GQM-01. **PRELIMINARY** marks a Phase 02B exploratory observation whose raw
output was not saved; it guides test design but is not evidence.

Technique abbreviations:
- EP: equivalence partitioning
- BVA: 3-point boundary value analysis
- DT: decision table
- ST: state-transition testing
- MCDC: MCC plus MC/DC
- RB: read-back of shared records
- RR: repeated-request test
- RBAC: role-based access checks
- ORD: deterministic ordering test
- FI: fault injection (recovery)
- MUT: mutation
- UC: use case (Playwright)
- A11Y: accessibility and usability tools
- PERF: k6

Levels: U = unit, I = integration, A = API, E = browser end-to-end, P = performance.

## 1. Requirements traceability matrix

| FR | WF | BR | Risk IDs | Source functions | Planned techniques | Levels | Unit test ID | API test ID | Browser test ID | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| FR-01 | W1 | BR-01 | PR-06, PR-08, PR-10 | F14, F49, F50, F22-F25, F55-F57 | EP, RB, RR, UC, A11Y, PERF | U, A, E, P | TBD | API-W1-04, API-W1-07, API-W1-08 + generated allocate cases (`test_generated_data.py`: valid fixture references, output null/omitted) | TBD | **PARTIALLY TESTED**: 3 API tests passed (valid allocation 201; persisted record and read-back, stock reserved not consumed; repeated allocation merged into one record). Not yet run: EP on other stock and line types, unit, E2E, PERF. Generated (06C): every valid allocate partition gives 201 with the exact quantity read back; items empty/omitted/wrong type rejected with no change. |
| FR-02 | W1 | BR-01 | PR-02 | F47 | EP, BVA, MUT | U, A | TBD | API-W1-05 + generated BVA lower (-0.00001, 0, 0.00001) and EP (below minimum, wrong type, null, omitted, 6 decimal places) | - | **PARTIALLY TESTED**: API-W1-05 passed (quantity 0 gives 400 and no change). Not yet run: negative and 3-point BVA values from generated data, unit tests, mutation. Generated (06C): 3-point lower boundary and EP classes pass against the live API (step 0.00001 verified by probe). |
| FR-03 | W1 | BR-01 | PR-02 | F48 (L966-980) | EP, BVA, RB, MUT, UC | U, A, E | `test_build_allocation_quantity.py::test_quantity_equal_to_available_is_accepted`, `::test_quantity_above_available_is_rejected` (04B feasibility) | API-W1-06 + generated BVA upper (99.99999, 100, 100.00001) and EP (above available, above 10 integer digits) | TBD | **PARTIALLY TESTED**: 2 of 2 feasibility unit tests passed (evidence `evidence/phase04b/06`, `07`, `10`); API-W1-06 passed (101 against 100 available gives 400 and read-back unchanged, `evidence/phase06a/`). Not yet run: the full EP/BVA set (incl. A − 0.00001; mutant `!=` survived, 04B-M1), mutation gate and browser tests. F48 at 15/19 statements and 6/10 branches. Generated (06C): 3-point upper boundary at the runtime limit passes; exact quantities read back. |
| FR-04 | W1 | - (CD-02) | PR-08 | F46, F48 (L959-964) | EP, MCDC (CD-02), RB | U, A | TBD | generated `stock_item` cases (unrelated part SQE-CMP-099, nonexistent, wrong type, null, omitted) | - | **PARTIALLY TESTED**: generated EP (06C): a stock item of another part gives 400 "Selected stock item does not match BOM line" with no change; nonexistent/wrong-type/null/omitted rejected. Not yet run: out-of-stock item, valid substitute/variant, MC/DC for CD-02, unit tests. |
| FR-05 | W1 | BR-04 (related; CD-05, CD-06) | PR-08 | F48 (L983-997) | EP, MCDC (CD-05, CD-06) | U, A | TBD | generated `output` cases (null and omitted accepted for the untracked line; nonexistent and wrong type rejected) | - | **PARTIALLY TESTED**: untracked line without output accepted; invalid output references rejected. Not yet run: output given for an untracked line, tracked part without/with output (needs a tracked fixture), MC/DC for CD-05/CD-06. |
| FR-06 | W1 | - | PR-05 | F55-F57, permission classes | RBAC | A, E | - | API-W1-01 to API-W1-04; API-W2-R1 (viewer create build), API-W2-R3 (manager create build) | TBD | **PARTIALLY TESTED**: build read, create and allocate decisions for both roles as expected (manager 200/201/201; viewer 200/403/403; records unchanged on denial). Not yet run: the browser access checks. |
| FR-07 | W2 | BR-03 | PR-07, PR-09 | F21, F30-F36, F12, F13, F17, F52, F58 | EP, BVA (output quantity), FI, UC, A11Y | U, I, A, E | TBD | API-W2-01, API-W2-04 | TBD | **PARTIALLY TESTED**: output created (201) and completed (200 queued, polled until completed; in stock at the SQE location; build completed = 5); finish refused while an output is in production. Not yet run: EP/BVA on output quantity, fault injection, unit, E2E, A11Y. |
| FR-08 | W2 | BR-03 (CD-07) | PR-04 | F43, F03 | ST, MCDC (CD-07) | U, A | TBD | API-W2-03, API-W2-04 | - | **PARTIALLY TESTED**: finish from PENDING gives 400 "must be in production state" (after the field check on `accept_incomplete`); with an incomplete output, 400 "has incomplete outputs"; no state change. Not yet run: unit tests and MC/DC for CD-07. |
| FR-09 | W2 | **BR-02 (CD-01)**, CD-04 | PR-03 | F41, F42, F19, F16, F15, F24, F02 | DT, MCDC (critical: CD-01, CD-04), RB, UC | U, A, E | TBD | API-W2-05, API-W2-03 (accept_incomplete) + generated finish input validation (accept_unallocated, accept_incomplete: true/false valid; non-boolean, null invalid) | TBD | **PARTIALLY TESTED**: CD-01 exercised at API level: 6 of 10 allocated and no flag gives 400 on `accept_unallocated` with no change; with the flag, COMPLETE and exactly 6 consumed (stock 94). CD-04: 400 on `accept_incomplete`. Not yet run: the full decision table, MCC/MC-DC, unit, E2E. Generated (06C): boolean partitions validated at input level on a PENDING build. |
| FR-10 | W2 | BR-04 (CD-03) | PR-03, PR-06 | F40, F44, F11, F18, F25 | DT (2 × 3), MCDC (CD-03), RB | U, A | TBD | API-W2-06, API-W2-07 + generated finish input validation (accept_overallocated: reject/accept/trim valid; non-member, null invalid) | - | **PARTIALLY TESTED**: allocated 12 of 10 required: default (reject) gives 400 with no change; `trim` consumes 10 (stock 90); `accept` consumes 12 (stock 88). Not yet run: unit tests and MC/DC for CD-03. Generated (06C): enum partitions validated at input level on a PENDING build. |
| FR-11 | W2 | BR-03 | PR-01, PR-07 | F07, F54, F51, F59, F06, F29 (CD-10) | ORD, RB, RR, FI, MUT | U, I, A | TBD | API-W2-01, API-W2-02 | TBD | **PARTIALLY TESTED**: finish gives COMPLETE (polled); stock reduced by exactly the allocation (100 to 90); allocations removed; outputs kept; repeated finish gives 400 with no second consumption. Not yet run: deterministic ordering (DC-01, Student 1), fault injection, mutation. |
| FR-12 | W2 | BR-03 | PR-01, PR-04, PR-05 | F07-F10, F37-F39, F53, F21 (auto-issue) | ST, ORD, RBAC, UC | U, I, A, E | TBD | API-W2-01 (issue), API-W2-02/03 (finish state rule), API-W2-R1, API-W2-R2 | TBD | **PARTIALLY TESTED**: PENDING to PRODUCTION (issue), PENDING to ON_HOLD (hold), ON_HOLD to CANCELLED (cancel), PRODUCTION to COMPLETE (finish); COMPLETE to finish rejected; viewer 403 on all transitions; manager 403 on delete. Not yet run: the full state-transition table (every disallowed transition per state), ORD (DC-01), E2E. |

Every FR has at least one planned verification at API or unit level. The browser column is "-" where
the requirement is not a visible UI flow; it is then verified at API and unit level.

## 2. Defect candidates linked to requirements

| Candidate | Related FR / BR | Status |
|---|---|---|
| DC-01 finish/cancel race | FR-11, FR-12 / BR-03 | Deterministic test pending (Student 1). Not reproduced in 06B: the API tests never overlap finish, cancel or hold. |
| DC-02 consumable allocation returns success | FR-01 / BR-01 | Uncertain (API weakness) |
| DC-03 repeated allocation increases quantity | FR-01, FR-10 / BR-04 | **Closed as not a defect**: API-W1-08 (one merged record of 12, no duplicate) and API-W2-06/07 (over-allocation rejected by default at finish; `trim` consumes 10, `accept` consumes 12). Behaves as documented. |
| DC-04 internal codes in transition errors | FR-12 / BR-03 | Usability question |
| DC-05 build line of another build accepted (allocated to that build) | FR-01 / A-07 | Found in 06C (probe and generated case, xfail strict); to triage |

Details are in [test-basis.md §7](test-basis.md#7-defect-candidates-not-requirements).

## 3. Server-side function inventory (pending coverage validation)

This is the Phase 03 inventory (F01-F57), regenerated from the pinned source with exact line ranges,
plus two functions found on the W2 call path in Phase 05A (F58-F59). It is **PROVISIONAL**: a candidate scope. Each
function must be confirmed on a W1/W2 call path (coverage contexts from API-level runs) and then
either covered to 100% statements and branches or explicitly justified. Entries marked "path to
verify" may be bypassed by `bulk_create` in `Build.allocate_stock`. CC* is an approximate cyclomatic
complexity counted from the syntax tree (decision points + 1); it is not the SonarQube value.
Paths are relative to `upstream/InvenTree/src/backend/InvenTree/`.

| ID | File | Function | Lines | CC* | Workflow / rule |
|---|---|---|---|---|---|
| F01 | `build/models.py` | `Build.clean` | 225-250 | 9 | Setup (build creation) - inclusion to justify |
| F02 | `build/models.py` | `Build.remaining` | 531-533 | 1 | W2 |
| F03 | `build/models.py` | `Build.incomplete_count` | 602-609 | 2 | W2 |
| F04 | `build/models.py` | `Build.is_partially_allocated` | 590-592 | 1 | W1/W2 |
| F05 | `build/models.py` | `Build.can_complete` | 649-671 | 6 | W2 |
| F06 | `build/models.py` | `Build.complete_allocations` | 674-977 | 33 | W2 |
| F07 | `build/models.py` | `Build.complete_build` | 1009-1046 | 5 | W2 |
| F08 | `build/models.py` | `Build.issue_build` | 1054-1064 | 1 | W2 (BR-03) |
| F09 | `build/models.py` | `Build.hold_build` | 1078-1082 | 1 | BR-03 |
| F10 | `build/models.py` | `Build.cancel_build` | 1095-1121 | 2 | BR-03 |
| F11 | `build/models.py` | `Build.trim_allocated_stock` | 1278-1328 | 7 | W2 |
| F12 | `build/models.py` | `Build.can_complete_output` | 1407-1469 | 11 | W2 |
| F13 | `build/models.py` | `Build.complete_build_output` | 1472-1544 | 4 | W2 |
| F14 | `build/models.py` | `Build.allocate_stock` | 1547-1661 | 12 | W1 |
| F15 | `build/models.py` | `Build.unallocated_lines` | 1994-2015 | 3 | W2 |
| F16 | `build/models.py` | `Build.is_fully_allocated` | 2017-2026 | 1 | W2 |
| F17 | `build/models.py` | `Build.is_output_fully_allocated` | 2028-2056 | 3 | W2 |
| F18 | `build/models.py` | `Build.is_overallocated` | 2058-2076 | 1 | W2 |
| F19 | `build/models.py` | `Build.are_untracked_parts_allocated` | 522-524 | 1 | W2 |
| F20 | `build/models.py` | `Build.is_active` | 2079-2086 | 1 | W1/W2 |
| F21 | `build/models.py` | `Build.create_build_output` | 1141-1250 | 12 | W2 (precondition step) |
| F22 | `build/models.py` | `BuildLine.allocated_quantity` | 2268-2280 | 2 | W1/W2 |
| F23 | `build/models.py` | `BuildLine.unallocated_quantity` | 2282-2291 | 1 | W1/W2 |
| F24 | `build/models.py` | `BuildLine.is_fully_allocated` | 2293-2300 | 2 | W1/W2 |
| F25 | `build/models.py` | `BuildLine.is_overallocated` | 2302-2306 | 1 | W1/W2 |
| F26 | `build/models.py` | `BuildItem.save` | 2336-2339 | 1 | W1 - path to verify |
| F27 | `build/models.py` | `BuildItem.clean` | 2341-2425 | 19 | W1 - path to verify |
| F28 | `build/models.py` | `BuildItem.check_allocated_quantity` | 2427-2487 | 8 | W1 - path to verify |
| F29 | `build/models.py` | `BuildItem.complete_allocation` | 2499-2518 | 2 | W2 |
| F30 | `build/serializers.py` | `BuildOutputSerializer.validate_output` | 257-290 | 8 | W2 |
| F31 | `build/serializers.py` | `BuildOutputQuantitySerializer.validate` | 318-340 | 5 | W2 |
| F32 | `build/serializers.py` | `BuildOutputCreateSerializer.validate_quantity` | 379-400 | 5 | W2 (precondition step) |
| F33 | `build/serializers.py` | `BuildOutputCreateSerializer.validate` | 442-470 | 5 | W2 (precondition step) |
| F34 | `build/serializers.py` | `BuildOutputCreateSerializer.save` | 472-486 | 2 | W2 (precondition step) |
| F35 | `build/serializers.py` | `BuildOutputCompleteSerializer.validate_location` | 582-589 | 3 | W2 |
| F36 | `build/serializers.py` | `BuildOutputCompleteSerializer.validate` | 607-616 | 2 | W2 |
| F37 | `build/serializers.py` | `BuildIssueSerializer.save` | 627-630 | 1 | W2 (BR-03) |
| F38 | `build/serializers.py` | `BuildHoldSerializer.save` | 641-645 | 1 | BR-03 |
| F39 | `build/serializers.py` | `BuildCancelSerializer.save` | 680-691 | 2 | BR-03 |
| F40 | `build/serializers.py` | `BuildCompleteSerializer.validate_accept_overallocated` | 740-747 | 3 | W2 |
| F41 | `build/serializers.py` | `BuildCompleteSerializer.validate_accept_unallocated` | 758-765 | 3 | W2 |
| F42 | `build/serializers.py` | `BuildCompleteSerializer.validate_accept_incomplete` | 776-783 | 3 | W2 |
| F43 | `build/serializers.py` | `BuildCompleteSerializer.validate` | 785-801 | 5 | W2 |
| F44 | `build/serializers.py` | `BuildCompleteSerializer.save` | 803-816 | 2 | W2 |
| F45 | `build/serializers.py` | `BuildAllocationItemSerializer.validate_build_line` | 889-907 | 4 | W1 |
| F46 | `build/serializers.py` | `BuildAllocationItemSerializer.validate_stock_item` | 918-923 | 2 | W1 |
| F47 | `build/serializers.py` | `BuildAllocationItemSerializer.validate_quantity` | 929-934 | 2 | W1 |
| F48 | `build/serializers.py` | `BuildAllocationItemSerializer.validate` | 945-998 | 9 | W1 |
| F49 | `build/serializers.py` | `BuildAllocationSerializer.validate` | 1036-1045 | 2 | W1 |
| F50 | `build/serializers.py` | `BuildAllocationSerializer.save` | 1047-1053 | 1 | W1 |
| F51 | `build/tasks.py` | `complete_build_allocations` | 89-107 | 3 | W2 |
| F52 | `build/tasks.py` | `complete_build_outputs` | 201-260 | 6 | W2 |
| F53 | `build/tasks.py` | `cancel_build` | 264-320 | 5 | BR-03 |
| F54 | `build/tasks.py` | `complete_build` | 324-400 | 6 | W2 |
| F55 | `build/api.py` | `BuildOrderContextMixin.get_build` | 743-748 | 2 | W1/W2 |
| F56 | `build/api.py` | `BuildOrderContextMixin.get_serializer_context` | 750-765 | 2 | W1/W2 |
| F57 | `build/api.py` | `BuildOrderContextMixin.create` | 767-777 | 1 | W1/W2 |
| | | *Added in Phase 05A (found on the W2 call path)* | | | |
| F58 | `build/api.py` | `BuildOutputComplete.post` | 859-891 | 4 | W2 |
| F59 | `build/models.py` | `Build.complete_outstanding_allocations` | 980-1001 | 1 | W2 |

Total: 59 candidate functions; summed CC* = 253.
