# Workflows, roles and shared record

Module: **Translation and Review** of Weblate 2026.11.2. Both workflows work on the same **translation unit**
(one source string in one language). W1 writes its text and state, and W2 reads and changes them.

Unit states (`weblate/utils/state.py` L16-29):

| Code | State |
|---|---|
| 0 | Empty (untranslated) |
| 10 | Needs editing |
| 11 | Needs editing (needs rewriting) |
| 12 | Needs editing (needs checking) |
| 20 | Translated |
| 30 | Approved |
| 100 | Read-only |

## W1: Translate a string

| | |
|---|---|
| Actor | Translator (`sqe_translator`, project team *Translate*) |
| Starting condition | The unit is untranslated (state 0, empty text). The project has review turned on. |
| User action | Open the unit, enter a Spanish translation, and save it as translated. In the API this is `PATCH /api/units/{id}/` with `{"target": [text], "state": 20}`. |
| Expected outcome | The unit holds the text in state 20 (*Translated*). If the text is longer than the string's `max-length` flag, the enforced check stores it as *Needs rewriting* (11) instead. Text longer than the hard limit is rejected with no change (BR-01). |
| Shared record | Writes the unit's `target` and `state` |

## W2: Review a translation

| | |
|---|---|
| Actor | Reviewer (`sqe_reviewer`, project team *Review*) |
| Starting condition | The unit was translated in W1 (state 20) |
| User action | Open the unit, check the text, then either **approve** it (`state: 30`) or **send it back** for editing (`state: 10`) |
| Expected outcome | Approve: state 30, and from then on only reviewers can change the unit (BR-03). Send back: state 10, and the translator corrects it through W1 again. |
| Shared record | Reads the text and state written by W1, then changes the state (and possibly the text) |

## Where the workflows run (pinned source, function IDs from test-basis §5)

| | API path | Browser path |
|---|---|---|
| Operation | `PATCH /api/units/{id}/` (write); `GET /api/units/{id}/`, `GET /api/translations/{project}/{component}/{language}/units/` (read) | Editor `/translate/sqe-translation-test/sqe-interface-strings/es/?q=…`; **Save and stay** / **Save and continue** (POST to the same URL) |
| Entry | F01 `UnitViewSet.perform_update` → F02 `_perform_unit_update` (serializer F03, F04) | F05 `handle_translate` → form F07 `TranslationForm.__init__` / F08 `clean` → F06 `perform_translation` |
| Shared core | F09 `Unit.translate` (F10, F12-F16, F21 enforced-check revert) → F22 `Unit.save_backend` | same |
| Permissions | `unit.edit` → F18 `check_edit_approved` (approved protection) → F19; `unit.review` → F17 `check_unit_review` → F20 `enable_review`, F19 | same; F07 also hides or disables the review choices by role |
| Screens | - | Component overview (translation status); editor with *Needs editing* checkbox (translator) or *Review state* radios (reviewer); messages area |

## Roles

These are the per-project teams Weblate creates for a private project (`weblate/auth/data.py`):
- the *Translate* team has the role "Translate" (`TRANSLATE_PERMS`);
- the *Review* team has the role "Review strings", which is `TRANSLATE_PERMS` plus `unit.review`,
  `unit.override` and `comment.resolve` (L262-266).

So the Reviewer can also translate.

### Role-permission matrix (API, observed 2026-11-28)

| Action | Translator: expected / observed | Reviewer: expected / observed | Anonymous | Evidence |
|---|---|---|---|---|
| View the SQE translation | allow / 200 | allow / 200 | deny / 404 (private project) | `07_api_probe_run3` |
| Translate an untranslated unit (state 20) | allow / 200 | allow / 200 | deny / 401 | `07`, `10_role_probe` |
| Mark a translated unit *needs editing* (state 10) | allow / 200 | allow / 200 | - | `07`, `10` |
| Approve (state 30) | deny / 400 "You do not have permission to approve translations." | allow / 200 | - | `07` |
| Change an approved unit (text or state) | deny / 403 "Only reviewers can change approved strings…" | allow / 200 | - | `07` |
| Delete a unit | deny / 403 | not tested | - | `10` |
| Change project settings | deny / 403 | deny / 403 | - | `10` |

### The same workflows in the web UI (observed 2026-11-28, `evidence/phase01b/ui/`)

| Step | Role | UI control | Result shown | API read-back |
|---|---|---|---|---|
| W1 translate *Welcome* | Translator | Editor: Spanish text box (counter `n/20`), *Needs editing* checkbox, **Save and stay** | Text saved, no failing checks | state 20 |
| W1 over the 20-character check | Translator | same | "The translation has been saved, however there are some newly failing checks: … Maximum length of translation"; *Needs editing (Needs rewriting)* ticked; check marked **Enforced** | state 11 |
| W1 over the hard limit (1,201 characters) | Translator | same | "Translation text too long!" (page banner and field error) | unchanged |
| W2 approve | Reviewer | **Review state** radio buttons: Needs editing / Waiting for review / Approved | *Approved* selected | state 30 |
| W2 send back | Reviewer | Review state → *Needs editing* | *Needs editing* selected | state 10 |
| Change an approved unit | Translator | Review state fixed at *Approved*; save buttons disabled | "Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed." | unchanged (the API also refuses with 403) |

**Figures (Phase 01B UI check).** Genuine captures from the browser pane (800 px wide, as taken in Phase 01B;
`evidence/phase01b/ui/README.md`). Full-screen 1920×1080 captures of the same screens, taken by the automated
Phase 05 tests, are in browser-testing.md (Figures 5.1-5.6) and are not repeated here.

![Translator](../evidence/phase01b/ui/01_translator_component_overview.jpg)

*Figure 1.1. Translator: SQE Interface Strings, Spanish, 5 strings, 0% translated.*

![W1 start](../evidence/phase01b/ui/02_W1_before_untranslated.jpg)

*Figure 1.2. W1 start: "Welcome" untranslated, counter `0/20`.*

![W1](../evidence/phase01b/ui/03_W1_entering_translation.jpg)

*Figure 1.3. W1: "Bienvenido" typed (`10/20`), not yet saved.*

![W1 saved](../evidence/phase01b/ui/04_W1_after_save.jpg)

*Figure 1.4. W1 saved: no failing checks; API read-back state 20.*

![BR-01](../evidence/phase01b/ui/05_BR01_21_chars_before_save.jpg)

*Figure 1.5. BR-01: 21 characters, counter `21/20`; the browser does not block typing.*

![BR-01](../evidence/phase01b/ui/06_BR01_21_chars_saved_needs_rewriting.jpg)

*Figure 1.6. BR-01: saved with the enforced "Maximum length" check; "Needs rewriting"; API state 11.*

![BR-01](../evidence/phase01b/ui/07_BR01_1201_chars_rejected.jpg)

*Figure 1.7. BR-01: 1,201 characters refused with "Translation text too long!"; API: unit unchanged.*

![W2](../evidence/phase01b/ui/08_W2_reviewer_sees_translated_unit.jpg)

*Figure 1.8. W2: the reviewer sees the translated unit and the three-way "Review state" control.*

![W2](../evidence/phase01b/ui/09_W2_approved.jpg)

*Figure 1.9. W2: "Approved" saved; API state 30.*

![W2 alternative](../evidence/phase01b/ui/10_W2_sent_back_needs_editing.jpg)

*Figure 1.10. W2 alternative: sent back as "Needs editing"; API state 10.*

![BR-03](../evidence/phase01b/ui/11_BR03_translator_cannot_change_approved.jpg)

*Figure 1.11. BR-03: on an approved string the translator sees the restriction message and disabled save buttons.*
