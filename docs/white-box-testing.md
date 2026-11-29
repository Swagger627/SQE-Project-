# White-box testing, static analysis and mutation testing (Phase 04, Student 1)

Pinned Weblate 2026.11.2 (`upstream/weblate`, commit `3562388`). `S/` = `upstream/weblate/weblate/`. Every figure
below comes from a saved run in `evidence/phase04/` (index: `evidence/phase04/README.md`).

## 1. Environment and commands

The white-box tests run Weblate's own test setup (`weblate.settings_test`, Weblate's `FixtureTestCase` and its
bundled test repositories) inside the test image, against the pinned source in `upstream/weblate`.

| Part | Choice | Why |
|---|---|---|
| Image | `sqe-weblate-test:2026.11.2` (`docker/test/Dockerfile`): the pinned Weblate image plus Weblate's own pinned test tools (pytest 9.2.0, pytest-django 4.14.0, coverage 7.17.3, pytest-cov 7.1.0, pytest-xdist 3.8.0, hypothesis, responses, standardwebhooks) and Cosmic Ray 8.9.0 | Same Python 3.14.10, Django 6.0.10 and dependencies as the application; no second environment to keep in sync |
| Code under test | `PYTHONPATH=/work/upstream/weblate`, so the tests import the committed pinned source (not the image's copy) | Coverage and mutation map to our files |
| Database | A throwaway PostgreSQL (`sqe-unit-db`, same pinned postgres image, data in tmpfs) on an internal network `sqe-unit` | The tests never connect to the `sqe-weblate` stack or its SQE fixture |
| Isolation | The repository is mounted **read-only**; only `out/` is writable. Weblate's test data goes to `CI_BASE_DIR=/tmp/sqe-unit` (`settings_test.py` L53-56) | No run can change `upstream/` or the tests; `verify_upstream.py` stays PASS |
| Secrets | None needed: the test database uses trust authentication on the internal network; test users are created inside each test transaction | Nothing to leak into logs |

| Command | What it does |
|---|---|
| `./scripts/whitebox.ps1 test` | All white-box tests with statement + branch coverage: JUnit, terminal report (9 modules), HTML (9 modules), XML and JSON (whole package), function-level table (`out/whitebox/function_coverage.md`) |
| `./scripts/whitebox.ps1 quick [-PytestArgs '-k name']` | The same tests without coverage (fast feedback) |
| `./scripts/whitebox.ps1 mutate [-PytestArgs validators\|permissions]` | Cosmic Ray sessions (section 7) |
| `./scripts/whitebox.ps1 sonar` | SonarQube Community analysis (section 6) |
| `./scripts/whitebox.ps1 down` | Removes the test database and SonarQube containers |

Measured cost: smoke test 9.5 s without coverage; a full run with coverage about 4-5 minutes (most of it writing
whole-package coverage reports). Weblate's test database is created once per container lifetime (`--reuse-db`).

## 2. Scope revalidation (the 22 functions)

The Phase 02 inventory (test-basis.md §5, generated from the source by `scripts/source_inventory.py`) was checked
again against the source and against the **actual call paths**. `tests/team/whitebox/test_call_paths.py` records
every Weblate function called during four real operations and asserts that each path reaches the expected
inventoried functions (`evidence/phase04/05_call_paths.json`):

| Operation | Inventoried functions reached |
|---|---|
| W1-API translator `PATCH /api/units/{id}/` (state 20) | F01-F04, F09, F10, F12-F16, F18, F19, F21-F26 |
| W2-API reviewer `PATCH` (state 30) | F01-F04, F09, F10, F14, F15, F17-F26 |
| W1-UI translator editor POST | F05-F26 (all except F27) |
| W2-UI reviewer sends back (Needs editing) | F05-F11, F14, F15, F17-F26 |

F20 is not reached on W1-API: the unit is not approved, so F18's `unit.approved and obj.enable_review and …`
stops at its first operand (BR-03 C1). F27 (glossary texts) is reached only for glossary permissions.

**Functions that run on these paths but are not inventoried** (103 with at least one decision in the 9 modules plus
`checks/base.py`, `utils/state.py`, `trans/util.py`; full list in `05_call_paths.json`) were reviewed. None holds a
W1/W2 business-rule decision of its own:

| Group | Examples | Why outside the 100% gate |
|---|---|---|
| Role engine (part of F26) | `_has_scoped_permission` | Shared by every Weblate permission. Its outcomes for `unit.edit`, `unit.review`, `unit.override`, `unit.template` and `meta:unit.flag` are asserted through F17/F18/F19/F23 with real roles. |
| Quality-check framework | `Unit._run_checks_unlocked`, `BaseCheck.*`, the other checks | Generic for ~60 checks. The BR-01 check itself (F21) and its enforcement (F09 L3401-3432) are in scope. |
| Persistence and history | `Unit.save`, `Unit.post_save`, `Unit.generate_change` | Generic model saving and audit history. The FR-05 no-change rule and the BR-04 normalisation live in F22, which is in scope. |
| Propagation feature | `Unit.propagate` | Copies a translation to other components; the W1/W2 effect (a propagated save counts as a change, F22 L2611) is covered. |
| Request dispatch, navigation | `translate`, `get_translate_unit`, `SearchNavigation.*` | Same category as F05/F06 (excluded). Browser flows are Phase 05. |
| Form input parsing | `PluralTextarea.value_from_datadict`, `ChecksumField.clean`, `PluralField.clean` | Transport. The alternatives cap in `value_from_datadict` repeats a limit that F15/F16 enforce authoritatively. |
| One-decision properties | `Translation.restrict_direct_editing`, `.suggestion_voting`, `.is_template`, `Unit.is_plural`, `Unit.edit_content_hash` | Executed in both directions by the F19/F23/F10 tests. |

**Result:** the 22-function scope (229 V(G) estimate) stands; no source-grounded correction was needed. The five
excluded functions keep their Phase 02 justification and are measured (section 3).

## 3. Statement and branch coverage

**Method.**
- Measured with coverage.py 7.17.3 in branch mode over the whole Weblate package (`tests/team/whitebox/coveragerc`).
- Nothing in the selected functions is excluded: only settings, Weblate's own tests and migrations are omitted, no
  pragma is added to `upstream/`, and Weblate's own `exclude_also` list is not used. A check of the JSON report shows
  **0 excluded lines** inside the 27 inventoried functions. All 683 measured files are the pinned
  `upstream/weblate/weblate` files: the tests import the real functions, and no test defines a copy.
- Per-function figures come from the function bodies in the pinned source (`function_coverage.py`). They were
  cross-checked independently against coverage.py's own per-function regions in the JSON report: the same
  410/410 and 268/268 (final audit).

| Measurement | Tests | Statements (22 functions) | Branches (22 functions) |
|---|---|---|---|
| Baseline: smoke test only (`01_smoke_test.txt`) | 1 passed | 79/410 (19.3%) | 35/268 (13.1%) |
| First full run (`02_coverage_baseline_run1.txt`) | 136 passed | 410/410 (100%) | 268/268 (100%) |
| **Final run** (`09_whitebox_final_run2.txt`, after the audit) | **161 passed, 1 xfailed (DC-02, strict), 0 failed, 0 skipped** | **410/410 (100%)** | **268/268 (100%)** |

### 3.1 All 27 inventoried functions (final run)

| ID | Function (`S/` path) | Body lines | Statements | Stmt % | Branches | Branch % | Gate |
|---|---|---|---|---|---|---|---|
| F01 | `api/views.py` `UnitViewSet.perform_update` | 4826-4836 | 4/4 | 100.0 | 0/0 | 100.0 | excluded (measured) |
| F02 | `api/views.py` `UnitViewSet._perform_unit_update` | 4840-4943 | 63/63 | 100.0 | 38/38 | 100.0 | in scope |
| F03 | `api/serializers.py` `UnitWriteSerializer.to_internal_value` | 4265-4267 | 3/3 | 100.0 | 2/2 | 100.0 | in scope |
| F04 | `api/serializers.py` `UnitWriteSerializer.validate_target` | 4270-4272 | 3/3 | 100.0 | 2/2 | 100.0 | in scope |
| F05 | `trans/views/edit.py` `handle_translate` | 1066-1088 | 9/17 | 52.9 | 5/12 | 41.7 | excluded (measured) |
| F06 | `trans/views/edit.py` `perform_translation` | 968-1058 | 21/33 | 63.6 | 7/14 | 50.0 | excluded (measured) |
| F07 | `trans/forms.py` `TranslationForm.__init__` | 774-858 | 42/42 | 100.0 | 16/16 | 100.0 | in scope |
| F08 | `trans/forms.py` `TranslationForm.clean` | 861-923 | 27/27 | 100.0 | 18/18 | 100.0 | in scope |
| F09 | `trans/models/unit.py` `Unit.translate` | 3317-3436 | 48/48 | 100.0 | 28/28 | 100.0 | in scope |
| F10 | `trans/models/unit.py` `Unit.prepare_translation_update` | 3244-3286 | 26/26 | 100.0 | 12/12 | 100.0 | in scope |
| F11 | `trans/models/unit.py` `Unit.validate_review_state` | 3219-3234 | 6/6 | 100.0 | 2/2 | 100.0 | in scope |
| F12 | `trans/models/unit.py` `Unit.get_max_length` | 3593-3608 | 10/10 | 100.0 | 8/8 | 100.0 | in scope |
| F13 | `trans/validators.py` `get_translation_text_max_length` | 62-66 | 5/5 | 100.0 | 0/0 | 100.0 | in scope |
| F14 | `trans/validators.py` `validate_translation_text_length` | 82-90 | 9/9 | 100.0 | 6/6 | 100.0 | in scope |
| F15 | `trans/validators.py` `validate_translation_text_change` | 109-125 | 12/12 | 100.0 | 8/8 | 100.0 | in scope |
| F16 | `trans/validators.py` `validate_multivalue_size` | 51-55 | 2/2 | 100.0 | 2/2 | 100.0 | in scope |
| F17 | `auth/permissions.py` `check_unit_review` | 788-815 | 20/20 | 100.0 | 20/20 | 100.0 | in scope |
| F18 | `auth/permissions.py` `check_edit_approved` | 833-873 | 21/21 | 100.0 | 18/18 | 100.0 | in scope |
| F19 | `auth/permissions.py` `check_can_edit` | 646-770 | 52/52 | 100.0 | 46/46 | 100.0 | in scope |
| F20 | `trans/models/translation.py` `Translation.enable_review` | 2099-2107 | 7/7 | 100.0 | 4/4 | 100.0 | in scope |
| F21 | `checks/chars.py` `MaxLengthCheck.check_target_params` | 572-573 | 2/2 | 100.0 | 0/0 | 100.0 | in scope |
| F22 | `trans/models/unit.py` `Unit.save_backend` | 2585-2669 | 29/29 | 100.0 | 18/18 | 100.0 | in scope |
| F23 | `auth/permissions.py` `check_direct_editing` | 275-296 | 11/11 | 100.0 | 10/10 | 100.0 | in scope |
| F24 | `auth/permissions.py` `check_enforced_2fa` | 248-248 | 1/1 | 100.0 | 0/0 | 100.0 | in scope |
| F25 | `trans/models/unit.py` `Unit.adjust_plurals` | 2362-2379 | 11/11 | 100.0 | 10/10 | 100.0 | in scope |
| F26 | `auth/permissions.py` `check_permission` | 307-413 | 17/25 | 68.0 | 15/22 | 68.2 | excluded (measured) |
| F27 | `auth/permissions.py` `get_glossary_permission_denial` | 252-260 | 6/9 | 66.7 | 5/8 | 62.5 | excluded (measured) |

| Scope | Statements | Branches |
|---|---|---|
| **22 in-scope functions (100% gate)** | **410/410 (100.0%)** | **268/268 (100.0%)** |
| 5 excluded functions (measured, outside the gate) | 57/88 (64.8%) | 32/56 (57.1%) |
| Whole Weblate package (for comparison; the tests target only W1/W2) | 34,280/134,241 (25.5%) | 2,631/33,176 (7.9%) |

No branch had to be defended as unreachable. Two branches cannot be reached through HTTP, so they were reached at
unit level and are documented:
- F02 L4891-4894 (OBS-01), because the serializer refuses blank text first;
- the `not new_target` operand of F02 L4871 (OBS-12).

Two defensive branches needed fault injection, which the tests state:
- F13's `except ValueError`, because a stored max-length flag is always valid;
- F09 L3423-3426, a save that reports success without recording a pending change.

Coverage counts lines and branches, not conditions: condition-level testing is in section 5, and section 7 shows how
strong the assertions are.

**Screenshots (evidence reproduction, 2026-11-28).** The full white-box suite was run again live in a terminal for
the report screenshots, with the same result as the final run: **161 passed, 1 xfailed** and 410/410 statements,
268/268 branches over the 22 functions (output kept in `evidence/phase04/screenshots/p04-01-whitebox-run.txt`).

![White-box test run](../evidence/phase04/screenshots/p04-01-whitebox-run.png)

*Figure 3.1. `./scripts/whitebox.ps1 test` in Windows Terminal: end of the coverage report (9 modules), the
per-scope table (22 in-scope functions 100% / 100%) and the pytest summary of the same run.*

![Coverage HTML report](../evidence/phase04/screenshots/p04-03-coverage-html.png)

*Figure 3.2. coverage.py HTML report of the final run (`evidence/phase04/09_coverage_html/index.html`), opened in
Microsoft Edge: whole-module figures for the 9 modules (34.7% overall, because the tests target the W1/W2 functions
only; the per-function figures are in section 3.1).*

### 3.2 Terminal report for the 9 modules (whole modules; final run)

```
Name                                                   Stmts   Miss Branch 
---------------------------------------------------------------------------
upstream/weblate/weblate/api/serializers.py             2409   1339    694 
upstream/weblate/weblate/api/views.py                   2685   1876    718 
upstream/weblate/weblate/auth/permissions.py             667    391    394 
upstream/weblate/weblate/checks/chars.py                 417    144    146 
upstream/weblate/weblate/trans/forms.py                 2262   1396    664 
upstream/weblate/weblate/trans/models/translation.py    1799   1293    632 
upstream/weblate/weblate/trans/models/unit.py           1629    565    696 
upstream/weblate/weblate/trans/validators.py             112     37     48 
upstream/weblate/weblate/trans/views/edit.py            1058    720    390 
---------------------------------------------------------------------------
TOTAL                                                  13038   7761   4382
```

The HTML report for these modules is `evidence/phase04/09_coverage_html/index.html`; the XML report covers the
whole package (`09_coverage.xml`).

### 3.3 Test suite (final run, `tests/team/whitebox/`)

| File | Functions / purpose | Passed |
|---|---|---|
| `test_br01_length.py` | F03, F04, F12-F16, F21 (BR-01 boundaries at N = 20 and H = 1200) | 27 |
| `test_permissions.py` | F17-F20, F23, F24 | 30 |
| `test_unit_save.py` | F09-F11, F22, F25 (save path; includes Weblate's repository-based cases) | 35 |
| `test_forms.py` | F07, F08 (editor form) | 16 |
| `test_api_update.py` | F02 (API update) | 13 |
| `test_mcdc.py` | MCC and MC/DC (section 5) | 14 |
| `test_cfg_f15.py` | F15 basis paths (section 4) | 6 |
| `test_mutation_kills.py` | tests added after mutation run 1 (section 7) | 14 |
| `test_mutation_equivalents.py` | domain facts behind the equivalent mutants (section 7) | 3 |
| `test_call_paths.py` | scope revalidation (section 2) | 1 |
| `test_dc02.py` | defect candidate DC-02 (1 passed + 1 strict xfail) | 1 (+1 xfail) |
| `test_smoke.py` | environment smoke test | 1 |
| **Total** | | **161 passed, 1 xfailed** |

Representative output (final run):

```
PASSED tests/team/whitebox/test_mcdc.py::BR03MCC::test_mcc_R1
PASSED tests/team/whitebox/test_mcdc.py::BR03MCC::test_mcc_R2
…
PASSED tests/team/whitebox/test_mcdc.py::BR03MCDC::test_pair_C3
XFAIL tests/team/whitebox/test_dc02.py::DC02ReadOnlyOriginalState::test_intended_behaviour_string_returns_to_translated
      - DC-02: original_state overwritten by save_backend (L2644) for read-only saves
============ 161 passed, 1 xfailed, 1 warning in 255.14s (0:04:15) =============
| **22 in-scope functions (100% gate)** | 410/410 | **100.0** | 268/268 | **100.0** |
```

The one warning is a `DeprecationWarning` from a third-party library (`openid`), not from Weblate or the tests.

## 4. Control-flow graph and cyclomatic complexity of F15

Target (Phase 02 choice): **F15 `validate_translation_text_change`**, `S/trans/validators.py` L98-125 (BR-01,
the hard limit for changed text). The function was re-read in the pinned source before the analysis.

![CFG of F15](img/cfg-f15.svg)

*Figure 4.1. Control-flow graph of F15, drawn from the pinned source (`docs/img/cfg-f15.svg`; a full-screen
capture of it is `evidence/phase04/screenshots/p04-04-cfg-f15.png`).*

| Block | Lines | Content | Successors |
|---|---|---|---|
| B1 | 109 | D1 `new_target == old_target` | T → B2, F → B3 |
| B2 | 110 | `return` | Exit |
| B3 | 111-113 | `is_multivalue = …`; D2 `len(new_target) > len(old_target)` | T → B4, F → B5 |
| B4 | 114 | `validate_multivalue_size(...)` | B5 |
| B5 | 115-119 | `stored = {…}`; `added = [… if … not in stored]`; D3a `added` (first operand of `or`) | T → B7, F → B6 |
| B6 | 119-121 | D3b `sum(new) > sum(old)` (second operand, evaluated only when `added` is empty) | T → B7, F → B8 |
| B7 | 122 | `validate_multivalue_size(...)` | B8 |
| B8 | 123-124 | `max_length = H`; D4 `any(len(text) > max_length for text in added)` | T → B9, F → Exit |
| B9 | 125 | `raise TranslationTextTooLongError` | Exit |

Conventions: the `or` on L119 is split into two decision nodes (short-circuit); comprehensions and generator
expressions are treated as expressions inside their block; exceptions raised inside the called validators (B4, B7)
are drawn dashed and not counted, as usual for McCabe complexity.

**Calculation.** N = 10 nodes (B1-B9, Exit), E = 14 edges (B1→B2, B1→B3, B2→Exit, B3→B4, B3→B5, B4→B5, B5→B7,
B5→B6, B6→B7, B6→B8, B7→B8, B8→B9, B8→Exit, B9→Exit), P = 1.
**V(G) = E − N + 2P = 14 − 10 + 2 = 6.** Check by decisions: D1, D2, D3a, D3b, D4 = 5 binary decisions, V(G) = 5 + 1 = 6.

**Independent paths (basis set), each executed on the real function** (`tests/team/whitebox/test_cfg_f15.py`;
every test traces the lines that ran inside F15 and asserts the path's blocks):

| Path | Blocks | Input (new, old; H = 1200) | Result | Test |
|---|---|---|---|---|
| P1 | B1(T) B2 | `['Ahoj']`, `['Ahoj']` | accepted, nothing checked | `F15BasisPaths::test_P1_identical_text` |
| P2 | B1(F) B3(F) B5(F) B6(F) B8(F) | `['b','a']`, `['a','b']` | accepted (reordered) | `test_P2_reordered_nothing_added_no_growth` |
| P3 | B1(F) B3(T) B4 B5(T) B7 B8(F) | `['a','b']`, `['a']` | accepted | `test_P3_more_items_with_new_text` |
| P4 | B1(F) B3(F) B5(T) B7 B8(F) | `['x'*1200]`, `['old']` | accepted (at H) | `test_P4_new_text_within_hard_limit` |
| P5 | B1(F) B3(F) B5(F) B6(T) B7 B8(F) | `['bb','bb']`, `['a','bb']` | accepted (grows, nothing new) | `test_P5_total_grows_without_new_text` |
| P6 | B1(F) B3(F) B5(T) B7 B8(T) B9 | `['x'*1201]`, `['old']` | refused (above H) | `test_P6_new_text_above_hard_limit` |

**Comparison with SonarQube.** SonarQube reports **7** for F15 (rule python:FunctionComplexity, section 6), as
does the AST estimate in `source_inventory.py`. The difference of 1 is a counting convention: SonarQube counts
the `if` clause of the list comprehension on L117 (`if normalize_stored_newlines(text) not in stored`) as a
decision point; the hand CFG keeps the comprehension inside block B5. Modelling that filter as its own decision
node would give 6 + 1 = 7. SonarQube does not count the `for` clauses of comprehensions and generator expressions
(otherwise F15 would be 12) and does not count `except` handlers: this explains, for example, F02 (AST 32,
SonarQube 29: three `except` clauses) and F13 (2 vs 1: one `except`).

## 5. MCC and MC/DC on the critical module `S/auth/permissions.py`

All rows below were executed against the real functions (`tests/team/whitebox/test_mcdc.py`), with real users,
teams and project settings. Each test also records which conditions Python actually evaluated: C2 through
`Translation.enable_review`'s cached value, C3 and B through a call-recording wrapper around the real
`check_unit_review` / `check_can_edit` (the real function still decides). Rows are logged to
`evidence/phase04/03_mcdc_rows.jsonl`.

### BR-03 approved-string protection, F18 `check_edit_approved` L845-854

Source: `if unit.approved and obj.enable_review and not check_unit_review(user, "unit.review", obj, skip_enabled=True): return Denied("Only reviewers can change approved strings. …")`

C1 = unit is approved (state 30), C2 = review enabled for the translation, C3 = the user may review.
D (deny) = C1 ∧ C2 ∧ ¬C3. Each condition is set through real data (unit state, project `translation_review`,
reviewer vs translator), and each test re-checks that the arranged condition values are the intended ones.

| Row | C1 | C2 | C3 | Evaluated (short circuit) | D | Outcome | Test (passed) |
|---|---|---|---|---|---|---|---|
| R1 | T | T | T | C1, C2, C3 | F | Allowed | `BR03MCC::test_mcc_R1` |
| R2 | T | T | F | C1, C2, C3 | **T** | **Denied** "Only reviewers can change approved strings." | `test_mcc_R2` |
| R3 | T | F | T | C1, C2 | F | Allowed | `test_mcc_R3` |
| R4 | T | F | F | C1, C2 | F | Allowed | `test_mcc_R4` |
| R5 | F | T | T | C1 | F | Allowed | `test_mcc_R5` |
| R6 | F | T | F | C1 | F | Allowed | `test_mcc_R6` |
| R7 | F | F | T | C1 | F | Allowed | `test_mcc_R7` |
| R8 | F | F | F | C1 | F | Allowed | `test_mcc_R8` |

All 8 combinations are feasible and executed (complete MCC). Under short circuit they produce 4 distinct
evaluations ({C1}, {C1,C2}, {C1,C2,C3} with C3 true or false).

**MC/DC pairs** (taken from the MCC table; each pair differs in exactly one condition and the decision flips):

| Condition | Pair | Outcomes | Test (passed) |
|---|---|---|---|
| C1 | R2 ↔ R6 | Denied ↔ Allowed | `BR03MCDC::test_pair_C1` |
| C2 | R2 ↔ R4 | Denied ↔ Allowed | `BR03MCDC::test_pair_C2` |
| C3 | R2 ↔ R1 | Denied ↔ Allowed | `BR03MCDC::test_pair_C3` |

Minimum MC/DC set {R1, R2, R4, R6} (N + 1 = 4 tests). In R6 and R4 the unchanged conditions are not evaluated;
the pairs are valid under masking MC/DC because a condition that is not evaluated cannot affect D. The planned
design (test-design.md §2) was confirmed without change.

### BR-02 approval eligibility, F17 `check_unit_review` L795-802 and L815

A = review enabled (`not obj.enable_review` → Denied), B = the user has the review role (`check_can_edit(user,
"unit.review", obj)`). Allowed = A ∧ B.

| A | B | Evaluated | Outcome |
|---|---|---|---|
| T | T | A, B | Allowed |
| T | F | A, B | Denied "You do not have permission to approve translations." |
| F | T | A | Denied "Translation reviews are turned off." |
| F | F | A | Denied "Translation reviews are turned off." |

Executed in `BR02MCCAndMCDC::test_mcc_all_combinations`; MC/DC pairs A: (T,T) ↔ (F,T), B: (T,T) ↔ (T,F) in
`::test_mcdc_pairs` (both passed). F20 `enable_review` (project review × workflow setting none/on/off, 6
combinations) is executed in `F20EnableReviewMCC::test_combinations`.

![MCC and MC/DC run](../evidence/phase04/screenshots/p04-02-mcdc-run.png)

*Figure 5.1. The MCC and MC/DC tests run live (`./scripts/whitebox.ps1 quick -PytestArgs '-k mcdc -rA'`): every
BR-03 combination R1-R8, the three BR-03 MC/DC pairs, BR-02 MCC and pairs, and F20 passed (14 passed, 10 subtests
passed).*

## 6. SonarQube static analysis

**Setup** (`tests/team/sonar/run_sonar.ps1`; evidence `04_sonar_final2.txt` and `sonar/`):
- **Tools:** SonarQube Community Build 26.10.0.133078 and scanner CLI 12.4.0.4321, both pinned by digest. The
  server is a throwaway container on 127.0.0.1, run only while needed, with a 3 GB memory limit (2.6 GB used).
- **Profile and gate:** the default Python profile "Sonar way core" (232 rules) and the default gate "Sonar way",
  both unchanged.
- **Analysed:** the 9 pinned modules that hold the W1/W2 functions (25,334 lines of code, 1,154 functions) as
  application code, and `tests/team` as test code. The final white-box coverage XML is imported.
- **Per-function complexity:** a second project, `sqe-weblate-complexity`, exists only for this (section 4). It uses
  a copy of the default profile in which only python:FunctionComplexity has threshold 0. Its issues are not findings.
- **Dashboard access:** anonymous read access is enabled on this local server only, so the screenshots below could
  be taken without signing in. This changes no profile, gate or result.

**Report screenshots (reproduction, 2026-11-28).** Figures 6.1-6.4 are full-screen captures of a re-analysis with
the same server, profiles, gate and sources, made for the report (the original in-app captures of the final
analysis are kept as `docs/img/sonar-*.jpg`). Two things differed and are recorded:
- The first re-analysis also scanned `tests/team/browser/node_modules/` (third-party packages installed for the
  Phase 05 browser tests, git-ignored) and reported 24 extra issues in a Lighthouse locale file. That is not project
  code: the runner now excludes `**/node_modules/**`, and the second re-analysis gives the same **2 open issues** as
  the final analysis (`evidence/phase04/sonar_evidence/`).
- Because it is not the project's first analysis, the gate now evaluates its new-code condition "new code has 0
  issues" (actual 0, OK). The other figures are unchanged.

![SonarQube overview](../evidence/phase04/screenshots/p04-06-sonar-overview.png)

*Figure 6.1. Project summary, overall code (SonarQube Community Build 26.10, MQR mode): gate Passed, Security 1 open
issue (C, the S2077 false positive), Reliability 0 (A), Maintainability 2 (A), coverage 34.7%, duplication 0.1%.*

| Measure | Value | What it shows |
|---|---|---|
| Quality gate | **Passed / OK, with no condition evaluated** | "Sonar way" has only conditions on new code (Figure 6.3). On a first analysis nothing is new code, so "Passed" says nothing about the quality of the existing code. It is reported for completeness, not as evidence of quality, and the gate was not changed. In the report re-analysis (a second analysis) the new-code condition is evaluated: 0 new issues, OK. |
| Reliability (bugs) | 0 issues, rating **A** | No reliability rule fired in the 9 modules |
| Security (vulnerabilities) | 1 issue, rating **C** | S2077, a false positive for W1/W2 (below), lowers the rating to C |
| Security hotspots | 0, review rating A | Nothing to review |
| Maintainability | 1 code smell, rating **A**; maintainability debt 2 min (debt ratio 0.0%) | MQR mode lists 2 maintainability issues: S3516 and the maintainability side of S2077. Total remediation effort shown on the issues page: 22 min. |
| Duplication | 0.1% (2 blocks, 32 lines, in `trans/models/translation.py`) | Very low duplication |
| Cyclomatic complexity | 4,444 over 1,154 functions: `unit.py` 755, `serializers.py` 749, `views.py` 693, `forms.py` 686, `translation.py` 619, `edit.py` 375, `permissions.py` 360, `chars.py` 158, `validators.py` 49 | Size-driven totals. Per in-scope function the highest are F19 33, F02 29, F22 22 and F09 20 (section 4 table). |
| Cognitive complexity | 4,552 | Similar to cyclomatic complexity |
| Coverage (whole 9 modules) | 34.7% (lines 40.5%, conditions 17.5%) | The tests target the W1/W2 functions only. SonarQube does not report coverage per function, so the gate-relevant figure is the per-function 100% in section 3. |

![SonarQube issues](../evidence/phase04/screenshots/p04-07-sonar-issues.png)

*Figure 6.2. All open issues of the project: 2, both in application code.*

| Rule | Location | Severity | W1/W2? | Source evidence | Classification and action |
|---|---|---|---|---|---|
| python:S2077 "make sure formatting this SQL query is safe" | `S/trans/models/unit.py:252`, `UnitQuerySet._bulk_update_values` (L188-256) | Vulnerability; security impact Medium | **No.** Batch update of stored units, called by `bulk_update_source_units` (L179-186), not on the W1/W2 call paths (section 2) | Only quoted model identifiers (`quote_name`) and database column types enter the SQL text. Every unit value goes through `get_db_prep_save` and the `params` list, as the code comment at L231-233 states. | **Observation, false positive** (OBS-13); no action |
| python:S3516 "refactor this method to not always return the same value" | `S/api/serializers.py:4289`, `NewUnitSerializer.validate` | Code smell, Blocker | **No.** Used when adding new strings through the API | DRF requires `validate()` to return the validated data; the method's job is to raise on invalid input. | **Observation, false positive** (OBS-13); no action |

Neither finding lies inside one of the 27 inventoried functions, and the test code had no issues with this profile.

![SonarQube quality gate](../evidence/phase04/screenshots/p04-08-sonar-gate.png)

*Figure 6.3. The default gate "Sonar way": every condition is a condition on new code.*

![SonarQube complexity of F15](../evidence/phase04/screenshots/p04-09-sonar-f15-complexity.png)

*Figure 6.4. SonarQube's cyclomatic complexity of F15 (`validate_translation_text_change`, L98) is 7 (section 4).*

## 7. Mutation testing

**Tool:** Cosmic Ray 8.9.0 (`tests/team/mutation/`). Two sessions cover the business-rule modules:

| Session | Module | Functions (bodies only) |
|---|---|---|
| `validators` | `S/trans/validators.py` (BR-01) | F13, F14, F15, F16 |
| `permissions` | `S/auth/permissions.py` (BR-02/BR-03, the critical module) | F17, F18, F19, F23, F24, plus the three `@register_perm` decorator lines |

**Scope.**
- Cosmic Ray's own line filter skips mutants outside these ranges.
- Signature lines are excluded: both modules use `from __future__ import annotations`, so mutating a type hint cannot
  change behaviour. Most of the 418 binary-operator mutants first generated for `permissions.py` were `X | Y` type
  hints; 44 runtime unions inside function bodies remain in scope.

**Isolation.**
- Every run mutates a copy of the Weblate package in `/tmp/mut` inside a disposable container.
- The repository is mounted read-only. The sequential `validators` run compared its copy with `upstream/` at the
  end: identical. `verify_upstream.py` is PASS.

**Test commands.** Each session runs only the relevant white-box test files, with `-x`, so a run stops at the first
failure. The configurations are `validators.toml` and `permissions.toml`; the run 1 versions are kept in
`evidence/phase04/mutation_run1_config/`.

### 7.1 Operators, with real examples from the runs

| Operator | Kind | Example: original → mutant (location) | Killed by (first failing test) |
|---|---|---|---|
| core ReplaceComparisonOperator `>` → `>=` | standard | `len(value) > MAX_TRANSLATION_ALTERNATIVES` → `>=` (F16 L52) | `F16MultivalueSize::test_count_bva` |
| core ReplaceAndWithOr | standard | `unit.approved and obj.enable_review …` → `… or obj.enable_review` (F18 L847) | `BR03MCC::test_mcc_R1` |
| core AddNot, ReplaceUnaryOperator, NumberReplacer, ReplaceTrueWithFalse, RemoveDecorator, ExceptionReplacer, ReplaceBinaryOperator | standard | see the survivor table (7.3) | - |
| **CMO-1 HardLimitConfusion** (BR-01) | custom | `return 10 * (max_length + 100)` → `return max_length` (F13 L66: H collapses onto N) | `F13HardLimit::test_h_follows_n` |
| | | `return 10 * (max_length + 100)` → `return max_length + 100` (the factor 10 forgotten) | `F13HardLimit::test_h_follows_n` |
| **CMO-2 DropPermissionCondition** (BR-02/BR-03) | custom | F18 L845-848 without `unit.approved` (any user without review rights is blocked on every unit when review is on) | `BR03MCC::test_mcc_R5` |
| | | F18 L845-848 without `obj.enable_review` (approved units stay protected after reviews are turned off) | `BR03MCC::test_mcc_R1` |
| | | F16 L51 without `is_multivalue` (every component gets the multivalue limits) | `F16MultivalueSize::test_not_multivalue_is_never_limited` |

The custom operators are in `sqe_cr_operators.py` and are registered as Cosmic Ray provider `sqe` (nothing is
installed). Their self-test, `test_operators.py` (5 passed), checks that:
- Cosmic Ray discovers both operators;
- their documented examples mutate as stated;
- on the real pinned source, CMO-1 finds the H formula and CMO-2 finds each BR-03 condition;
- every mutant compiles.

The run 1 logs list `sqe/HardLimitConfusion` and `sqe/DropPermissionCondition` among the 215 available operators.

Note on how kills are recorded. The MCC tests also assert which conditions Python evaluated, and `-x` reports only
the first failing test. So some BR-03 mutants are first detected by that evaluation check. Example: dropping
`obj.enable_review` is first detected at R1, where the outcome is unchanged; it also flips the outcome of R4. Every
such mutant also changes an outcome in a later row.

### 7.2 Runs and score

| | Run 1 (all mutants) | Run 2 (the 22 run-1 survivors, first kill tests) | **Run 3 (the 22 run-1 survivors, final tests after the audit)** |
|---|---|---|---|
| Executed | 275 (91 + 184) | 22 | 22 |
| Killed | 253 | 19 | **18** |
| Survived | 22 | 3 | **4** (S03, S10, S14, S17: all equivalent) |
| Incompetent / timeout / abnormal | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

Run 2 counted S14 as killed, but its killing test used a state that Weblate's own validation forbids (auto-accept
without voting). The final audit reclassified S14 as equivalent and removed that test, and run 3 confirms the
result. Tests were only added between runs, never weakened, so mutants killed in run 1 stay killed.

**Score calculation (final):**
- Killed = 253 (run 1) + 18 (run 3) = **271**; executed = 275; equivalent = 4; incompetent = 0.
- Mutation score over all executed mutants = 271 / 275 = **98.5%**.
- Mutation score with the equivalent mutants excluded = 271 / (275 − 4) = 271 / 271 = **100%**.
- Initial score (run 1) = 253 / 275 = **92.0%**: `validators` 83/91 = 91.2%, `permissions` 170/184 = 92.4%.
- Custom operators in run 1: CMO-1 killed 2/2. CMO-2 killed 25/31 (2/2 in `validators`, 23/29 in
  `permissions`). Of its 6 survivors (S09-S14), 4 were killed later; S10 and S14 are equivalent.

![Final mutation score](../evidence/phase04/screenshots/p04-05-mutation-final.png)

*Figure 7.1. `tests/team/mutation/final_score.ps1` computes the final score from the saved Cosmic Ray summaries of
run 1 and run 3 (no new mutation run): 253 + 18 = 271 of 275 killed, 98.5%, and 100% with the four equivalent
mutants excluded. The script lists the run-3 survivors with run 3's own numbering S01-S04, which are S03, S10, S14
and S17 of the run-1 numbering used in section 7.3.*

Per-operator tables are in `evidence/phase04/mutation/mutation_run1_summary.md`. Run 2 and run 3 re-ran only the
run-1 survivors, matched by operator, occurrence and position (`tests/team/mutation/only_survivors.py`).

**Rule for "killable".** Some input allowed by the function's interface (its parameters) **and** by Weblate's own
data validation must tell the mutant apart. A mutant that differs only on data Weblate's validation forbids is
equivalent. Where a kill relies on a parameter combination that no current Weblate caller uses, the table says
"latent".

### 7.3 All 22 surviving mutants of run 1

| # | Location | Mutation | Why the tests missed it | Class | Killing test (run 3 result) |
|---|---|---|---|---|---|
| S01 | F15 L109 | `new == old` → `new < old` | Every "too long" test used a new text that sorts after the old one | Killable (missing input class) | `test_v_new_text_sorting_before_old_text_is_still_checked` (killed) |
| S02 | F15 L109 | `==` → `<=` | As S01 | Killable | same (killed) |
| S03 | F15 L109 | `==` → `is` | - | **Equivalent** (see 7.4) | - (survives) |
| S04 | F15 L113 | `len(new) > len(old)` → `!=` | No test shrank an over-limit stored list. Stored repository text is intentionally unlimited (F15 docstring). | Killable (missing boundary case) | `test_v_fewer_alternatives_of_stored_text_not_rechecked` (killed) |
| S05 | F15 L119 | `sum(new) > sum(old)` → `!=` | No test removed text from an over-limit total | Killable | `test_v_shrinking_total_not_rechecked` (killed) |
| S06 | F15 L113 | `>` → `<` | The count check was only reached together with added text, which re-validates anyway | Killable: API request with 101 empty alternatives and state 0 on an untranslated TBX string | `test_v_more_alternatives_of_stored_text_checked_by_count` (killed) |
| S07 | F15 L113 | `>` → `is not` | As S04 (small integers compare like `!=`) | Killable | as S04 (killed) |
| S08 | F14 L82 | `if add_alternative` → `if not add_alternative` | Only visible at exactly 100 alternatives | Killable: the editor-form call (`allow_stored=True`) on a string with 100 stored alternatives | `test_v_add_alternative_only_when_requested` (killed) |
| S09 | F19 L668 | CMO-2 drops `user.is_authenticated` | The anonymous account normally has an e-mail, so the check never fired for it | Killable through an **unusual but valid configuration**. Weblate stores accounts without an e-mail as NULL (`User.save`, auth/models.py L1061-1062). If `ANONYMOUS_USER_NAME` names such an inactive account, `create_anonymous` keeps its fields (auth/utils.py L339-369). | `test_p_configured_anonymous_account_without_email_is_asked_to_sign_in` (killed) |
| S10 | F19 L673 | CMO-2 drops `project and` | - | **Equivalent** (see 7.4) | - (survives) |
| S11 | F19 L713 | CMO-2 drops `component and` | Refusals were tested on translations and components only | Killable | `test_p_refusal_on_objects_without_component` (killed) |
| S12 | F19 L751 | CMO-2 drops `translation and` | No vote check on a component | Killable, latent: F19 accepts a Component with `is_vote=True`, but today's only vote caller passes translations | `test_p_vote_check_on_component` (killed) |
| S13 | F19 L754 | CMO-2 drops `not is_vote` | Votes were tested with auto-accept 0 only | Killable | `test_p_vote_allowed_when_auto_accept_is_configured` (killed) |
| S14 | F19 L756 | CMO-2 drops `translation.suggestion_voting` | - | **Equivalent** (see 7.4); the run-2 kill used a forbidden state | - (survives) |
| S15 | F19 L714 | `permission == "unit.review"` → `>=` | Only `unit.edit` and `unit.review` were tested. Weblate also checks `unit.template` through F19 (L924), which sorts after `unit.review`. | Killable | `test_p_denial_message_for_permissions_sorting_after_unit_review` (killed) |
| S16 | F19 L725 | as S15, non-restricted branch | As S15 | Killable | same (killed) |
| S17 | F19 L757 | `suggestion_autoaccept > 0` → `!= 0` | - | **Equivalent** (see 7.4) | - (survives) |
| S18 | F19 L700 | `is None` → `is not None` | Matters only for members limited to some languages; no test had one | Killable, latent: no current caller passes `allow_limited_without_language` explicitly | `test_p_explicit_limited_language_argument_is_respected` (killed) |
| S19 | F19 L700 | `not (x is None)` (AddNot) | As S18 | Killable, latent | same (killed) |
| S20 | F18 L848 | `skip_enabled=True` → `False` | Only the message differs, and no test combined an approved unit with a read-only translation | Killable. The audit confirmed the state is reached by a normal `Component.save()`: approved units stay at state 30 while the translation becomes read-only. | `test_p_approved_unit_in_read_only_translation_reports_read_only` (killed) |
| S21 | F19 L757 | `> 0` → `> 1` | The auto-accept test used 2, not the boundary value 1 | Killable (BVA gap) | `test_p_autoaccept_threshold_one` (killed) |
| S22 | F23 L263 | `@register_perm("meta:unit.direct_edit")` removed | The tests called F23 directly instead of through `user.has_perm` | Killable | `test_p_direct_edit_is_a_registered_permission` (killed) |

**Summary:**
- 22 survivors analysed: 18 killable (all killed), 4 equivalent, 0 unresolved.
- Causes of the killable survivors:
  - boundaries or input classes the tests had not chosen: S01/S02, S04-S08, S13, S15/S16, S21;
  - object types, parameters and role setups not exercised: S11, S12, S18/S19;
  - an outcome asserted without its message: S20;
  - a registration only reachable through `has_perm`: S22;
  - a configuration state: S09.

### 7.4 The four equivalent mutants

| # | Mutation | Why no valid input can tell it apart | Supporting check |
|---|---|---|---|
| S03 | F15 L109 `if new_target == old_target: return` → `if new_target is old_target: return` | The two lists are never the same object, so the mutant continues for equal lists. Reading the rest of F15 for `new == old`: L113 is false (same length). Every new text is in `stored`, so `added` is empty. The two sums are equal, so L119 is false. `any(…)` over the empty `added` is false, so nothing is raised. The only extra work is `get_translation_text_max_length`, whose only exception (`ValueError`) is caught. The result is the same as the early return: no error. | Line-by-line reading (no data fact needed) |
| S10 | F19 L673 `if project and not check_enforced_2fa(…)` → `if (not check_enforced_2fa(…))` | `project` is always a saved Project. Every accepted object type reaches it through a non-nullable foreign key (Component, Category), as the object itself (Project), or through such an object (Translation, ProjectLanguage, CategoryLanguage). Any other type raises TypeError at L663-665, before L673. Project defines no `__bool__`/`__len__`, so it is always truthy. | `test_mutation_equivalents.py::test_s10_project_is_never_none` |
| S14 | F19 L756 condition without `translation.suggestion_voting` | The mutant differs only when auto-accept > 0 while voting is off. Weblate refuses that state on every input path: `Component.clean()` (component.py L6361-6367), `WorkflowSetting.clean()` (workflow.py L220-226), the forms (model validation), and the API serializers (`instance.clean()` L2581, `prospective.clean()` L4135). A translation takes both values from the same source (workflow setting or component, translation.py L2121-2131). | `test_s14_auto_accept_requires_voting_on_every_input_path` |
| S17 | F19 L757 `suggestion_autoaccept > 0` → `!= 0` | Both possible sources are `PositiveSmallIntegerField` (component.py L861, workflow.py L108). The database refuses negative values, so for every storable value `> 0` and `!= 0` agree. | `test_s17_negative_auto_accept_cannot_be_stored` (IntegrityError) |

## 8. Findings from this phase

| ID | Kind | Summary | Evidence |
|---|---|---|---|
| DC-02 | Defect candidate (product) | A read-only string whose text is filled while read-only keeps state 100 after the read-only flag is removed. `Unit.translate()` deliberately keeps `original_state` for STATE_READONLY saves (F09 L3380-3383, comment: "FillReadOnlyAddon does this"), but `save_backend` then overwrites it (F22 L2644); `update_state` restores the overwritten value (L2155-2157). The audit confirmed the add-on's call `unit.translate(…, target_state)` with STATE_READONLY (addons/generate.py L258-263). The behaviour contradicts the code's own comment, so it is not intended; it is outside the W1/W2 user flows but inside two in-scope functions (F09, F22). The strict xfail asserts the intended behaviour, so a fix shows as an unexpected pass. | `tests/team/whitebox/test_dc02.py` |
| OBS-12 | Observation | A PATCH without `target` is refused with the plural-count message instead of "Please provide both…"; the `not new_target` operand of F02 L4871 is unreachable | `test_api_update.py` |
| OBS-13 | Observation | The two SonarQube findings are false positives outside W1/W2 | section 6 |
| OBS-01 | Observation, confirmed at source level | F02 L4891-4894 is unreachable through HTTP; reached by a direct call | `test_api_update.py::test_non_empty_state_with_empty_target_branch` |

DC-01 (PUT on translation units) was not revisited: it is an API-contract issue already reproduced in Phase 03. No
pinned source was changed, and no upstream issue was opened.

## 9. Failed attempts and corrections (all kept as evidence)

| What happened | Correction |
|---|---|
| The first smoke run used `--no-migrations`; Weblate needs its migrations (a database sequence) | Removed the option; the smoke test passed (`01_smoke_test.txt`) |
| 240 s per coverage run, mostly whole-package report writing | HTML limited to the 9 modules; mutation runs without coverage |
| My test expectations were wrong several times. The first runs of each test module had failures, which were fixed in the tests, never in the source. | Each fix was checked against the source. Wrong expectations were: <ul><li>bots need `allow_bot` to join teams;</li><li>a category-language check depends on the category's components;</li><li>autofix adds the source's trailing newline;</li><li>enforced checks are inherited from the project by default;</li><li>the fuzzy labels read "Needs editing (Needs checking)";</li><li>F20 is not reached on W1 (short circuit);</li><li>decorated functions report the decorator line.</li></ul> |
| One behaviour I assumed turned out wrong in Weblate itself | `translate(…, STATE_READONLY)` loses `original_state`: recorded as DC-02, not "fixed" in the test |
| One of my tests did not reach its intended path (F15 growth) | Rewritten; the CFG path tests now trace the lines that executed |
| The CMO self-test failed at first (parso prefix handling) | Fixed in the operators before any mutation run counted them |
| SonarQube runs 1-4: no plain "Sonar way" Python profile in 26.10, a wrong rule parameter name, an export before background processing finished, a wrong hotspots API parameter | Fixed one by one; runs 1-5 and the final run are kept |
| The sequential `permissions` mutation run would have taken about 3.5 hours | Stopped after 71 mutants. The partial session was saved with SQLite's backup API and continued on 10 parallel Cosmic Ray HTTP workers. Same session, no mutant run twice. |
| Run 2 attempts 1-2 failed before executing any mutant (the exec container had no source copy, then no operator path) | Fixed in `run_parallel.sh`; attempt 3 ran all 22 survivors |
| Phase 03 regression run 1 failed at start: pytest-django, newly in the shared image, tried to configure Django for the HTTP-level API tests | `-p no:django` added to `tests/team/api/pytest.ini`. Run 2 then had 2 HTTP timeouts while 10 mutation workers saturated the CPU; run 3 on an idle machine: 178 passed, 2 xfailed. |
| A redirect from a nested PowerShell wrote one log in UTF-16 | Converted to UTF-8; content unchanged |
| **Final audit (after Student 1's review):** the S14 kill used a state that Weblate's validation forbids (auto-accept without voting) | S14 reclassified as equivalent, its test removed, and a domain check added (`test_mutation_equivalents.py`). Mutation run 3 re-ran all 22 survivors: 18 killed, 4 equivalent. Score corrected from 98.9% (272/275) to 98.5% (271/275). |
| **Final audit:** three killing tests reached their state by direct database updates (S06 with a stored `['x', '']`, S09 with an empty e-mail that `User.save` would never store, S20 with the read-only flag set by a queryset update) | Rewritten to reach the same behaviour through Weblate's own code: the API serializer (S06), `create_anonymous` with an account that has a NULL e-mail (S09), and `Component.save()` (S20). The S08 test now uses the editor form's call (`allow_stored=True`). All still kill their mutants (run 3). |
| **Final audit:** an S03 check I had added proved nothing, because the original returns before the code it meant to show | Removed; S03 rests on the line-by-line argument in §7.4 |

## 10. Status of the Phase 04 requirements

| Requirement | Status |
|---|---|
| Reproducible source-level environment, smoke test, commands | Done (section 1) |
| 100% statement and branch coverage of the selected business logic | **Done: 22/22 functions, 410/410 statements, 268/268 branches** (cross-checked against coverage.py's own function regions) |
| Function-level, selected-scope and whole-package coverage; HTML, XML and terminal reports | Done (section 3) |
| CFG, basis paths, manual V(G), comparison with SonarQube | Done (section 4): V(G) 6, SonarQube 7, difference explained |
| Complete MCC and MC/DC pairs on the critical module | Done (section 5): BR-03 8/8 MCC and 3 MC/DC pairs; BR-02 4/4 and 2 pairs |
| SonarQube metrics, findings and screenshots | Done (section 6). Limitation: the gate has only new-code conditions, so its "Passed" on a first analysis is not evidence about the existing code. |
| Mutation score, 2 custom operators, ≥ 15 survivors analysed, killable mutants killed | Done (section 7): 22 analysed, 18 killed, 4 equivalent; 98.5% of all mutants, 100% without the equivalent ones |
| CI quality gate on GitHub Actions, a blocked PR, a documented fix through a PR | Not part of this phase; done in Phase 07 (ci-defects-quality-gates.md): coverage and mutation gates on every PR, PR #1 blocked, PR #10 fixes DC-02 |
| Browser, accessibility, security, performance and recovery levels | Not part of this phase. Browser and accessibility: done in Phase 05 (browser-testing.md); security, performance and recovery: done in Phase 06 (security-testing.md, performance-recovery.md) |

## 11. Conclusions and limitations

**Conclusions.**
- The 22 functions that implement W1/W2 are fully covered at statement and branch level by tests that call the real
  pinned source.
- The two critical permission rules hold for every combination of their conditions (MCC), and each condition is shown
  to matter on its own (MC/DC).
- The assertions are strong. Of 275 mutants, all except 4 provably equivalent ones are killed, including every
  mutant of the two business-rule operators that can change behaviour.
- The audit also turned the 22 survivors into 14 new tests that close real gaps: boundary values (auto-accept 1, 100
  alternatives), object types, a role setup (members limited to some languages), and message checks.
- White-box testing found one defect candidate (DC-02) and one misleading error message (OBS-12). SonarQube found no
  issue in the W1/W2 functions.

**Limitations.**
- Coverage is line and branch coverage. Condition-level coverage was done only where required: MCC/MC/DC on BR-02
  and BR-03.
- Mutation testing covers the two business-rule modules (`validators.py`, `permissions.py`), not the save-path
  functions in `unit.py` or the form and API functions. Their branches are covered (section 3), but their assertion
  strength was not measured by mutation.
- Three kills rely on interfaces no current Weblate caller uses (S12, S18/S19, "latent"), and one on an unusual
  configuration (S09). They are reported as such rather than as everyday scenarios.
- The final SonarQube analysis was the project's first, so its new-code gate had nothing to judge. (The report
  re-analysis in section 6 evaluated the new-code condition: 0 new issues, because the code did not change.) A gate
  on overall code is part of the CI phase.
- DC-02 lies outside the W1/W2 user flows and still needs team triage. No upstream issue was opened, and the pinned
  source was not changed.

**Traceability.** Every FR's unit-level tests are listed in [traceability.md](traceability.md). All 12 FRs stay
PARTIALLY TESTED at the end of this phase; after the browser level (Phase 05) and the non-functional level
(Phase 06) passed, all 12 are FULLY VERIFIED (traceability.md).
