# Test basis: Weblate 2026.11.2, Translation and Review

Expected behaviour comes from the pinned source (`upstream/weblate`, commit `3562388`) and the English
documentation in `upstream/weblate/docs/`. It was then checked against the running application (Phase 01B
evidence). `S/` = `upstream/weblate/weblate/`.

## 1. Sources used

| Source | Used for |
|---|---|
| `S/api/views.py` `UnitViewSet.perform_update` (L4825-4838), which delegates to `_perform_unit_update` (L4839-4935) | Unit update through the API: plural check, read-only check, state/target rules (L4871-4894), edit permission (L4896-4898), approval permission (L4900-4903), translate and length errors (L4925-4930) |
| `S/api/serializers.py` `UnitWriteSerializer` (L4262-4271) | Blank text allowed only with state 0; length validation of new text |
| `S/auth/permissions.py` `check_unit_review` (L773-815), `check_edit_approved` (L818-875), `check_can_edit` (L632-772, approval message L725-728) | BR-02, BR-03 |
| `S/trans/models/translation.py` `enable_review` (L2097-2108) | BR-02 condition A |
| `S/trans/validators.py` (L25-90) and `S/trans/models/unit.py` `get_max_length` (L3590-3608) | BR-01 hard limit |
| `S/checks/chars.py` `MaxLengthCheck` (L559-573); `S/trans/models/unit.py` enforced checks in `translate()` (L3399-3420) | BR-01 flag limit |
| `S/auth/data.py` roles (L262-266) and per-project teams `ACL_GROUPS` (L337-) | Roles |
| `S/utils/state.py` (L16-29) | State codes |
| Docs: `docs/workflows.rst` (reviews), `docs/admin/checks.rst` (enforcing checks, L102-), `docs/admin/projects.rst` (enforced checks, L1015-1027), `docs/formats.rst` (translation flags, L101-) and `docs/api.rst` (`PATCH /api/units/`, L3129-) | Intended behaviour |

## 2. Business rules

### BR-01 Translation length (boundary)

A string with the flag `max-length:N` (here N = 20) has **two** limits:

| Text length L | Rule | Outcome |
|---|---|---|
| L ≤ N | the `max-length` check passes | saved as requested (state 20) |
| N < L ≤ 10·(N+100) | the `max-length` check fails; it is **enforced** on our component, so `translate()` stores the text as *Needs rewriting* (11) (`unit.py` L3399-3420) | saved, state 11 |
| L > 10·(N+100) = 1200 | `validate_translation_text_length` raises "Translation text too long!" (`validators.py` L58-90; serializer L4268-4271) | **400**, nothing changes |

Without the flag, N falls back to `max(100, 10 × source length)` (the docker image default) or 10,000.

**Observed** (`07_api_probe_run3`):

| Length | Result |
|---|---|
| 19 | 200, state 20 |
| 20 | 200, state 20 |
| 21 | 200, state 11 |
| 1199 | 200, state 11 |
| 1200 | 200, state 11 |
| 1201 | 400 `{"attr": "target", "detail": "Translation text too long!"}`, unit unchanged |

### BR-02 Approval decision (two Boolean conditions)

Approving (requesting state 30) is allowed only when **A ∧ B** holds (`views.py` L4900-4903 →
`check_unit_review`):
- **A** = review is enabled for the translation (`Translation.enable_review`, L2097-2108): the project's
  `translation_review` must be on. Per-language workflow settings, if they exist, can then turn review off
  for that language, but never on when the project has it off;
- **B** = the user holds `unit.review` for the translation (role "Review strings", through `check_can_edit`).

A is evaluated first (`permissions.py` L795-802). If it is false, B is never checked.

| A (review on) | B (review permission) | Expected | Observed |
|---|---|---|---|
| T | T | approve, 200, state 30 | 200, state 30 |
| T | F | 400 "You do not have permission to approve translations." | 400, as expected, unchanged |
| F | T | 400 "Translation reviews are turned off." | 400, as expected, unchanged |
| F | F | 400 "Translation reviews are turned off." (A short-circuits) | 400, as expected, unchanged |

### BR-03 Approved strings are protected (state change)

On an approved unit (state 30) with review enabled, `unit.edit` is denied to anyone without review
permission: "Only reviewers can change approved strings…" (`check_edit_approved`, L843-856). The API
answers **403** (`views.py` L4896-4898). This applies to text and to state-only changes. A reviewer may
edit the approved text, keep it approved, or move it back to translated or needs editing.

**Observed:**
- Translator, text change: 403.
- Translator, state 30 → 10: 403. The unit stayed approved.
- Reviewer, new text kept approved: 200, state 30.
- Reviewer, 30 → 20: 200.

### BR-04 Text and state must agree

| Request | Rule (source) | Observed |
|---|---|---|
| empty text, state 0 | allowed (serializer allows blank only for state 0, L4262-4266) | 200 |
| empty text, state 20 | blank text rejected by the serializer before the view's own "non empty state with empty target" check | 400 "This field may not be blank." |
| text, state 0 | "Can not use empty state with non empty target" (`views.py` L4886-4889) | 400 |
| text, state 10 or 20 | allowed | 200 |
| text, state 11 or 12 | "This state cannot be set manually." (L4875-4876) | 400 |
| text, state 100 | "Invalid state" (L4878-4884) | 400 |
| text, state 5 (not a choice) | serializer `ChoiceField` | 400 `invalid_choice` |
| state missing | "Please provide both state and target for a partial update" (L4871-4873) | 400 |
| text, state 30 | BR-02 | see BR-02 |

## 3. Assumptions and justifications

| ID | Assumption | Justification |
|---|---|---|
| A-01 | The REST API and the web editor apply the same rules | Both call `Unit.translate` and the same permission checks. **Confirmed in Phase 01B for W1, W2, BR-01 and BR-03:** each UI action matched the API read-back (`evidence/phase01b/ui/`). |
| A-02 | A *Needs rewriting* (11) result for over-length text counts as "the rule rejected the translation as finished" | Weblate stores the text but does not count it as translated (`docs/admin/checks.rst`, enforcing checks). The hard limit is the only outright rejection. |
| A-03 | "Send back for editing" in W2 is a reviewer setting state 10 | The API and the editor offer *Needs editing* as a state. A suggestion-based review flow exists but is out of scope. |

## 4. Observations for later phases (not yet classified as defects)

| ID | Observation | Evidence |
|---|---|---|
| OBS-01 | Through the API, the view's "Can not use non empty state with empty target" branch (`views.py` L4891-4894) cannot be reached with `target: [""]`, because the serializer already rejects blank text. A candidate for the white-box phase (infeasible branch or defensive code). | `07` BR-04 rows |
| OBS-02 | A reviewer who approves an over-length text gets **200**, but the unit is stored as state 11, not the requested 30. The API phase should check whether the response body reports the stored state. | `07_api_probe_run3` BR-03 block |
| OBS-03 | The hard limit is 10·(N+100), far above the configured N. Only the enforced check limits text at N, and only by changing the state. | BR-01 |
| OBS-04 | Weblate creates a glossary component automatically for every project, so the SQE project has 2 components | `06_seed_run2` |
| OBS-05 | The editor does not limit length on the client (no `maxlength`; the counter shows `21/20`). Both limits are enforced only by the server. In the UI they show as "The translation has been saved, however there are some newly failing checks: … Maximum length of translation" and "Translation text too long!" | `ui/05`-`07` |
| OBS-06 | For a translator on an approved string, the editor disables the save buttons but leaves the text box editable. The server refuses the change anyway (403). | `ui/11`, `07` |
| OBS-07 | Reset keeps Weblate's change history, so a "Has been translated" check can appear on reset strings. It does not block saving. | `ui/02` |
