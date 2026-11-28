# Business rules (Weblate 2026.11.2, Translation and Review)

Four rules, each taken from the pinned source (`S/` = `upstream/weblate/weblate/`) and checked on the running
SQE fixture in Phase 01B. The function IDs (Fxx) refer to the inventory in [test-basis.md](test-basis.md#5-server-side-function-inventory-and-white-box-scope).
The assignment's three required rule types are:
- **boundary:** BR-01;
- **decision with two or more Boolean conditions:** BR-02 and BR-03;
- **change of state:** BR-03 and BR-04.

Phase 01B results are **preliminary** (manual probes). **Phase 04:** every rule's functions are at 100% statement and branch coverage, with MCC/MC/DC for BR-02/BR-03 and mutation testing with CMO-1 (BR-01) and CMO-2 (BR-02/BR-03) (docs/white-box-testing.md). **Phase 03:** every rule has passing formal API tests:
- BR-01: DT-04 and the generated BVA at N and H;
- BR-02: DT-01;
- BR-03: DT-02, W2-06/07, D06;
- BR-04: DT-03, W1-04, the generated `state` and `target` classes.

The evidence is in `evidence/phase03/`. The unit-level (white-box, Phase 04) and browser (Phase 05) tests have also
passed; the non-functional tests (Phase 06: security, performance, recovery) have passed too (see
[traceability.md](traceability.md), security-testing.md, performance-recovery.md).

## BR-01 Translation length (boundary)

**Description.** A translation with the flag `max-length:N` (fixture: N = 20, from `#, max-length:20` in the PO
file) has two limits.
1. **Quality-check limit N.** Text longer than N fails the `max-length` check. Saving is **not refused**.
   Because the component enforces this check (`enforced_checks = ["max-length"]`), `Unit.translate` stores
   the text with state 11 (*Needs editing: needs rewriting*) instead of the requested 20 or 30.
2. **Hard limit H = 10 × (N + 100).** Fixture: H = 1200. Text longer than H is **refused** (API 400, UI error
   "Translation text too long!") and nothing is stored.

| | |
|---|---|
| Preconditions | The unit exists. The user may edit it (BR-03). N comes from the flag. Without the flag, N = max(100, 10 × source length), because `LIMIT_TRANSLATION_LENGTH_BY_SOURCE_LENGTH` is True in the running image. Units that are not yet saved fall back to 10,000. |
| Expected | L ≤ N: saved as requested. N < L ≤ H: saved, state 11, failing enforced check (UI: "The translation has been saved, however there are some newly failing checks: … Maximum length of translation"). L > H: refused, unit unchanged. Text already stored is not re-validated (`allow_stored`). |
| Source | F21 `MaxLengthCheck.check_target_params` (`S/checks/chars.py` L569-573); enforced-check revert in F09 `Unit.translate` (`S/trans/models/unit.py` L3288-3436; block L3399-3420); F12 `Unit.get_max_length` (L3590-3608); F13 `get_translation_text_max_length` (`S/trans/validators.py` L58-66); F14 `validate_translation_text_length` (L69-90); F15 `validate_translation_text_change` (L98-125); F04 `UnitWriteSerializer.validate_target` (`S/api/serializers.py` L4269-4272); F08 `TranslationForm.clean` (`S/trans/forms.py` L860-923) |
| Boundary values | L ∈ {19, 20, 21} around N, and {1199, 1200, 1201} around H (plus 0 and 1, see BR-04) |
| Preliminary result | 19 and 20 gave state 20; 21 gave state 11; 1199 and 1200 gave state 11; 1201 gave 400 with no change (API, `evidence/phase01b/07_api_probe_run3.txt`); UI messages in `evidence/phase01b/ui/06`, `07` |
| Requirements | FR-02, FR-03 |
| Techniques | EP, 3-point BVA (both limits), decision table DT-04, statement and branch coverage, custom mutation operator CMO-1 |

## BR-02 Approval decision (two Boolean conditions)

**Description.** Requesting the *Approved* state (30) succeeds only if **A ∧ B** holds:
- **A** = review is enabled for the translation. `Translation.enable_review` (F20) is the project's
  `translation_review`; if per-language workflow settings exist, their `translation_review` decides, but
  only when the project has review on.
- **B** = the user holds `unit.review` for the translation, through the role "Review strings" (F19 `check_can_edit`).

Exact source:
- In the API, F02 `_perform_unit_update` (`S/api/views.py` L4900-4903):
  `if new_state == STATE_APPROVED: can_review = user.has_perm("unit.review", translation)`. If that fails, it
  raises `ValidationError({"state": reason})`.
- `has_perm` calls F17 `check_unit_review` (`S/auth/permissions.py` L773-815). For a Translation, this checks
  `if obj.is_readonly: Denied`, then `if not obj.enable_review: Denied("Translation reviews are turned off.")`,
  then `return check_can_edit(...)`, which denies with "You do not have permission to approve translations."
  (L725-728).
- A is evaluated before B (short circuit).
- In the UI, F07 and F08 only offer *Approved* to users with `unit.review`.

| A (review on) | B (`unit.review`) | Expected | Preliminary result |
|---|---|---|---|
| T | T | 200, state 30 | 200, state 30 |
| T | F | 400 "You do not have permission to approve translations.", unchanged | as expected |
| F | T | 400 "Translation reviews are turned off.", unchanged | as expected |
| F | F | 400 "Translation reviews are turned off." (A decides first), unchanged | as expected |

| | |
|---|---|
| Preconditions | The requested state is 30. The text is not empty. The translation is not read-only. The user can edit the unit (otherwise BR-03 / 403). |
| Requirements | FR-08, FR-09 |
| Techniques | Decision table DT-01, MC/DC (A, B), role-based API and Playwright tests, mutation (CMO-2) |

## BR-03 Approved strings are protected (change of state)

**Description.** An approved unit can be changed (text **or** state) only by a user with review permission,
as long as review is enabled. Exact compound condition, in F18 `check_edit_approved` (`S/auth/permissions.py`
L818-873, condition L845-854):

```python
if unit.approved and obj.enable_review and not check_unit_review(user, "unit.review", obj, skip_enabled=True):
    return Denied("Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed.")
```

Here, C1 = `unit.approved` (state 30), C2 = `enable_review` (F20), and C3 = the user has the review role.
`skip_enabled=True` means C3 tests only the role. Editing is denied when **C1 ∧ C2 ∧ ¬C3**. A read-only
unit is denied earlier (L839-842).

| | |
|---|---|
| Preconditions | The user holds `unit.edit` (Translate or Review team) |
| Expected | Translator on an approved unit: API **403** `permission_denied`. The UI shows the message above, the *Review state* is fixed at *Approved*, and the save buttons are disabled. Nothing changes. Reviewer: may keep the unit approved with new text (BR-01 still applies), or move it to 20, 10 or 0. If review is turned off (C2 false), approved units are editable by translators again. |
| Source | F18 (above); API call site F02 L4896-4898 (`can_edit = user.has_perm("unit.edit", unit)` → 403); UI call sites F05 `handle_translate` (`S/trans/views/edit.py` L1061-1088) and F07 `TranslationForm.__init__` (`S/trans/forms.py` L773-858) |
| Preliminary result | Translator: text change 403, state-only change 403. Reviewer: 30→30 with new text, 30→20 and 30→10 all 200. UI restriction in `evidence/phase01b/ui/11`. |
| Requirements | FR-11 |
| Techniques | Decision table DT-02 (8 combinations), **MCC and MC/DC (critical module: `S/auth/permissions.py`, F18)**, state-transition tests, mutation (CMO-2) |

## BR-04 Text and state must agree (change of state)

**Description.** Through the API, a write needs **both** `target` and `state`. Only some states may be set
manually, and the text must match the state. The checks run in this order:

| # | Check (location) | Refused with |
|---|---|---|
| 1 | `state` must be a `StringStateEnum` value (serializer `ChoiceField`) | 400 `invalid_choice` |
| 2 | Blank text is allowed only when state is 0 (F03 `to_internal_value`, `S/api/serializers.py` L4263-4267) | 400 "This field may not be blank." |
| 3 | Both `state` and `target` must be present (F02 L4871-4873) | 400 "Please provide both state and target for a partial update" |
| 4 | State 11 or 12 cannot be set manually (L4875-4876) | 400 "This state cannot be set manually." |
| 5 | Allowed states are 0, 10, 20, 30; anything else (e.g. 100) is refused (L4878-4884) | 400 "Invalid state" |
| 6 | State 0 needs empty text (L4886-4889) | 400 "Can not use empty state with non empty target" |
| 7 | States 10, 20, 30 need text (L4891-4894). Through the API, check 2 already blocks `[""]` (OBS-01). | 400 "Can not use non empty state with empty target" |
| 8 | State 30 also needs BR-02. Changing an approved unit also needs BR-03. | see BR-02, BR-03 |
| 9 | A text list must have one item per plural form: F25 `Unit.adjust_plurals` (`S/trans/models/unit.py` L2359-2379), checked in F02 | 400 "Number of plurals does not match" |
| 10 | Model layer, on every save path (API and UI): F22 `save_backend` (L2640-2643) turns translated-or-higher with empty text into 0, and 0 with text into 20 | (normalised, not refused) |

| | |
|---|---|
| Expected | Allowed: (empty, 0), (text, 10), (text, 20), (text, 30 with BR-02). Every refused request leaves text and state unchanged. Saved state may still become 11 (BR-01). |
| Preliminary result | All 10 combinations probed behaved as expected (`evidence/phase01b/07_api_probe_run3.txt`). |
| Requirements | FR-04 (and FR-01, FR-10 for the allowed combinations) |
| Techniques | Decision table DT-03, EP on `state` and `target`, state-transition tests, branch coverage of F02 |
