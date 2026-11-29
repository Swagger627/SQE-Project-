# Requirements traceability

Every requirement links to its rule, the source functions, risks, tests and evidence. Non-functional test IDs are the
executed Phase 06 tests ([security-testing.md](security-testing.md), [performance-recovery.md](performance-recovery.md)). Browser test IDs are the executed Playwright flows (UC-nn-M / A1 / A2 / E1 / E2,
[browser-testing.md](browser-testing.md) §4). The API test IDs map to executed pytest tests (test-design.md, status note); the
unit tests are the executed white-box test classes in `tests/team/whitebox/` (Phase 04,
`evidence/phase04/`). Phase 01B probes stay *preliminary evidence*. After Phase 06 every mandatory
planned test listed for each FR (unit, API, browser and, where listed, non-functional) has passed with evidence, so
all 12 FRs are **FULLY VERIFIED** (GQM-01). Open defect candidates and observations are listed separately (§2) and
are triaged in Phase 08.

- **Status** (defined in [progress-log.md](progress-log.md#1-gqm-definitions)): NOT TESTED, PARTIALLY TESTED,
  FULLY VERIFIED.
- **Test-ID prefixes:**

  | Prefix | Level |
  |---|---|
  | UT | Unit (white-box) |
  | API | API and integration |
  | PW | Playwright |
  | NF | Non-functional |

## 1. Matrix

| FR | BR | Source (Fxx) | Risks | Unit tests (**white-box, executed and passed, Phase 04**; `tests/team/whitebox/`) | API tests (**executed and passed, Phase 03**) | Browser tests (**Playwright, executed and passed, Phase 05**) | Non-functional (**executed and passed, Phase 06**) | Evidence | Status |
|---|---|---|---|---|---|---|---|---|---|
| FR-01 Save a valid translation | BR-04 | F02, F03, F04, F09, F14; UI F05, F06, F08 | PR-05, PR-07, PR-10 | `F09Translate` (save, autofix, control chars), `F22SaveBackend`, `F02ApiUnitUpdate::test_translate_and_approve` | API-GEN target/state classes; API-ST-T01; read-back API-RB-01 | UC-01-M, UC-01-A1, UC-03-A1 | NF-K6-01/02 (RC-03: p95 73-76 ms with 1 user, 113-139 ms with 5), NF-REC-01/02 | `07_api_probe_run3` W1; `ui/02`-`04`; `evidence/phase06/perf/`, `recovery/` | FULLY VERIFIED |
| FR-02 Over N → Needs rewriting | BR-01 | F21, F09, F06 | PR-04, PR-12 | `F21MaxLengthCheck` (19/20/21), `F09Translate::test_enforced_check_*` (state 11 on and off) | API-BVA-N (19/20/21), API-DT04-1…3 | UC-02-E1, UC-03-E2, UC-06-M, UC-06-A1 | NF-A11Y-01 (message; axe-core and Lighthouse, Phase 05) | `07` BR-01; `ui/05`, `06` | FULLY VERIFIED |
| FR-03 Over H → refused | BR-01 | F13, F14, F15, F04, F08 | PR-04 | `F14ValidateLength`, `F15ValidateChange` and `F15BasisPaths` P1-P6 (1199/1200/1201), `F13HardLimit`, `F03F04Serializer`, `F08FormClean::test_length_limits`, `F02ApiUnitUpdate::test_limit_lowered_by_submitted_flags` | API-BVA-H (1199/1200/1201), API-DT04-4 | UC-01-E1, UC-04-E2, UC-06-E1 | - | `07` BR-01; `ui/07` | FULLY VERIFIED |
| FR-04 Text/state mismatch refused | BR-04 | F02 (L4871-4894), F03, F22 (L2640-2643), F25 | PR-03 | `F02ApiUnitUpdate::test_rule_rejections_leave_unit_unchanged`, `::test_non_empty_state_with_empty_target_branch` (OBS-01), `F03F04Serializer`, `F22SaveBackend::test_state_normalisation`, `F25AdjustPlurals` | API-DT03-xx (one invalid value each), API-ST-D02/D03/D09 | UC-01-E2 | - | `07` BR-04 | FULLY VERIFIED |
| FR-05 Repeat is idempotent | BR-04 | F09, F22 (L2605-2613), F06 | PR-06, PR-11 | `F22SaveBackend::test_identical_save_returns_false_and_records_nothing`, `::test_each_compared_field_counts_as_a_change` | API-REP-01…03 (repeat each write, count units and changes) | UC-02-A2 | NF-REC-01/02 (no duplicate after retry) | `07` repeat; `evidence/phase06/recovery/` | FULLY VERIFIED |
| FR-06 No edit without rights | BR-03 | F18, F19, F24; F26 (black box) | PR-13 | `F19CheckCanEdit` (e-mail, 2FA, lock, agreement, denials, voting, billing), `F24Enforced2FA`, `F23DirectEditing`, `F18CheckEditApproved::test_read_only_*` | API-ACC-01…04 (anonymous 401/404, non-member 404) | UC-05-E1, UC-05-E2, UC-06-E2; PW-SEC-01…07 (Phase 06) | NF-ZAP-01/02 (no High alert), NF-AUDIT-01 (1 finding, documented decision), SC-01…07, API-SEC-01…04 | `07` access, `10_role_probe`; `evidence/phase06/` | FULLY VERIFIED |
| FR-07 Reviewer sees text and state | - | F07, API read | PR-05 | `F07FormInit` (choices by role and state) | API-RB-02 (GET after W1) | UC-03-M (reviewer sees text and state) | - | `ui/08` | FULLY VERIFIED |
| FR-08 Reviewer approves | BR-02 | F02 L4900-4903, F17, F20, F08 | PR-01 | `F17CheckUnitReview::test_unit_and_translation`, `BR02MCCAndMCDC` (A∧B), `F08FormClean::test_reviewer_choices`, `F02ApiUnitUpdate::test_translate_and_approve` | API-DT01-1, API-ST-T04, API-ST-T12 | UC-03-M, UC-03-A1, UC-03-A2 | - | `07` W2; `ui/09` | FULLY VERIFIED |
| FR-09 Approval refused unless A ∧ B | BR-02 | F17, F19, F20 | PR-01, PR-09 | `BR02MCCAndMCDC` (4 combinations, MC/DC pairs), `F17CheckUnitReview::test_review_turned_off`, `F20EnableReview`, `F20EnableReviewMCC` (6 combinations) | API-DT01-2…4, API-ST-D01/D04/D05/D08 | UC-03-E1 | - | `07` BR-02 | FULLY VERIFIED |
| FR-10 Send back, then correct | BR-04 | F02, F08, F09 | PR-05, PR-07 | `F08FormClean::test_reviewer_choices`, `::test_fuzzy_keeps_existing_fuzzy_state`, `F09Translate` | API-ST-T05, T06, T07, T10 | UC-02-M, UC-02-A1, UC-04-M, UC-04-A1, UC-04-A2 | - | `07` W2 alternative; `ui/10` | FULLY VERIFIED |
| FR-11 Approved units protected | BR-03 | F18 (L845-854), F02 L4896-4898, F07 | PR-02, PR-09 | `BR03MCC` R1-R8 (MCC), `BR03MCDC` pairs C1/C2/C3, `F18CheckEditApproved`, `F02ApiUnitUpdate::test_approved_unit_protected_from_translator` | API-DT02-1…8, API-ST-D06/D07, API-ST-T08/T09/T13/T14 | UC-05-M, UC-05-A1, UC-05-A2, UC-05-E1 | - | `07` BR-03; `ui/11` | FULLY VERIFIED |
| FR-12 Stale review state refused | BR-03, BR-04 | F08 (L894-899), F10, F11 | PR-08 | `F11ValidateReviewState`, `F10PrepareTranslationUpdate`, `F08FormClean::test_stale_review_state_*`, `::test_source_changed_meanwhile`, `::test_translation_changed_meanwhile_by_someone_else` | - (the API has no stale-state field) | UC-02-E2, UC-04-E1 (stale save refused through the text-conflict check); **PW-FR12-01/02** (Phase 06: state-only change in a second browser window, FR-12's own message, browser-testing.md §4) | - | `evidence/phase04/` (unit), `evidence/phase05/` UC-02-E2, UC-04-E1, `evidence/phase06/browser/` | FULLY VERIFIED |

## 2. Coverage summary (actual, 2026-11-29, after Phase 07)

| Measure | Value |
|---|---|
| Requirements with at least one planned test at every applicable level | 12 / 12 |
| Requirements whose API tests all passed (run 6; regression after Phase 04: 178 passed, 2 xfailed) | **12 / 12** (`evidence/phase03/08_api_coverage.md` §3; `evidence/phase04/10_phase03_regression_run3.txt`) |
| Requirements whose unit (white-box) tests all passed (Phase 04 final run: 161 passed, 1 xfailed for DC-02) | **12 / 12** (`evidence/phase04/09_junit_final.xml`: 162 test cases, 161 passed and 1 xfailed; its header says `tests="205"` because pytest also counts subtests) |
| Statement / branch coverage of the 22 in-scope functions | **100% (410/410) / 100% (268/268)** (`evidence/phase04/09_function_coverage_final.md`) |
| Mutation score of the business-rule modules | 98.5% (271/275); 100% with the 4 equivalent mutants excluded (docs/white-box-testing.md §7) |
| Use-case flows automated in Playwright and passing (Phase 05 final run: 38 passed incl. accessibility and usability) | **30 / 30** (6 main, 12 alternative, 12 exception; `evidence/phase05/03_junit_final_before_fix.xml`) |
| Non-functional tests (Phase 06) passed | k6 4/4 runs within RC-03; recovery 2/2; security controls 7/7, API-SEC 4/4, PW-SEC 7/7, FR-12 browser 2/2 (desktop run 47/47); ZAP: no High alert; pip-audit: 1 finding with a documented decision |
| FULLY VERIFIED (GQM-01) | **12 / 12 (100%)** |
| Business rules linked to a requirement and executed at API level | 4 / 4 |
| High risks linked to a requirement and a D3 test set | PR-01, PR-02, PR-04, PR-07, PR-08 (5/5); PJ-01 is a project risk |
| Observations added in Phase 06 | OBS-17 to OBS-21 (test-basis.md §4: CSP inline styles, static-file headers, language cookie, msgpack advisory, cache outage hangs a save) |
| Continuous integration (Phase 07) | Every test level above, the 100% coverage gate and all 275 mutants run on every pull request; `main` passed all gates (run 46255042714: white-box 161 + 1 xfail, API 178 + 2 xfail, browser 47/47, controls 11/11; ci-defects-quality-gates.md §3) |
| Confirmed defects (Phase 07 triage, issues #2-#9) | 8: DC-02 (FR-04, PR-03, S2; fixed by PR #10, closed), DC-01 (FR-01/FR-08, PR-05), OBS-12 (FR-04, PR-03), OBS-09 (FR-04, PR-03), OBS-08 (FR-07, PR-05), OBS-21 (FR-01/NFR-04, PR-11), OBS-15 (FR-06, PR-12), OBS-06 (FR-11, PR-02); none changes a FULLY VERIFIED status: each requirement's own rule holds, the defects lie in the API contract, usability, outage handling or a path outside W1/W2 (ci-defects-quality-gates.md §9) |

## 3. Rules, risks and tests (reverse view)

| BR | Requirements | Main technique | Risks |
|---|---|---|---|
| BR-01 | FR-02, FR-03 | 3-point BVA, DT-04, CMO-1 | PR-04 |
| BR-02 | FR-08, FR-09 | DT-01, MC/DC, CMO-2 | PR-01, PR-09 |
| BR-03 | FR-06, FR-11, FR-12 | DT-02, MCC/MC/DC (F18), CMO-2 | PR-02, PR-08 |
| BR-04 | FR-01, FR-04, FR-05, FR-10, FR-12 | DT-03, EP, state transitions | PR-03, PR-06 |
