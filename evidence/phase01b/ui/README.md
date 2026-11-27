# Phase 01B UI verification (2026-11-28)

The UI was checked in a Chromium-based browser pane at http://127.0.0.1:8080/ with the synthetic accounts
`sqe_translator` and `sqe_reviewer` (passwords from the git-ignored `local/sqe-accounts.env`). No screenshot
shows a password, token or cookie. After every UI action, the same unit was read back through the REST API as
admin (`api_readback.txt`). The fixture was restored afterwards (`restore_after_ui.txt`).

| # | Screenshot | Role | What it shows |
|---|---|---|---|
| 01 | `01_translator_component_overview.jpg` | Translator | SQE Interface Strings, Spanish: 5 strings, 0% translated |
| 02 | `02_W1_before_untranslated.jpg` | Translator | *Welcome* untranslated. The length counter reads `0/20`. A "Has been translated" check points to an earlier API probe (see note 1). |
| 03 | `03_W1_entering_translation.jpg` | Translator | "Bienvenido" typed, `10/20`, "Unsaved changes!" |
| 04 | `04_W1_after_save.jpg` | Translator | Saved. The text is shown, *Needs editing* is unchecked, and no checks remain. API: **state 20**, translated |
| 05 | `05_BR01_21_chars_before_save.jpg` | Translator | *Save changes*: 21 characters, counter `21/20`. No client-side block. |
| 06 | `06_BR01_21_chars_saved_needs_rewriting.jpg` | Translator | Message: "The translation has been saved, however there are some newly failing checks: Mismatched exclamation mark, Maximum length of translation". The box *Needs editing (Needs rewriting)* is ticked, and the check is labelled **Enforced** (no Dismiss button). API: **state 11** |
| 07 | `07_BR01_1201_chars_rejected.jpg` | Translator | 1,201 characters: page banner and field error **"Translation text too long!"**. API: the unit is unchanged (still the 21-character text, state 11). |
| 08 | `08_W2_reviewer_sees_translated_unit.jpg` | Reviewer | *Welcome* shows "Bienvenido" with the **Review state** control: Needs editing / Waiting for review (selected) / Approved |
| 09 | `09_W2_approved.jpg` | Reviewer | *Approved* selected and saved. API: **state 30**, approved |
| 10 | `10_W2_sent_back_needs_editing.jpg` | Reviewer | *Needs editing* selected and saved. API: **state 10**. The unit was then approved again (API: state 30) to set up screenshot 11. |
| 11 | `11_BR03_translator_cannot_change_approved.jpg` | Translator | The approved unit: Review state fixed at *Approved*, message "Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed.", both save buttons **disabled** (checked in the page: `disabled=true`) |

## Observations

1. **Change history survives a reset.** Reset returns text and state to the baseline but keeps Weblate's change
   history (by design, see `docs/environment.md`). The "Has been translated" check in 02 shows the earlier probe
   value. It does not block saving. Tests that count failing checks must allow for it, or ignore that check.
2. **Extra check from the test text.** The 21-character text ended with "!!", which also triggered the
   *Mismatched exclamation mark* check. The length result (enforced check, state 11) is independent of it.
   Later tests should use plain text.
3. **The browser does not stop long input.** The text box has no `maxlength`. The counter turns into `21/20`
   but does not block typing. Both limits are enforced on the server.
4. **The controls depend on the role.** The Translator gets a *Needs editing* checkbox. The Reviewer gets a
   three-way *Review state* control. On approved strings, the Translator sees the restriction message and
   disabled save buttons, although the text box remains editable. The server also refuses the change (403 in
   the API checks, `07_api_probe_run3`).
5. **The UI and the API agree.** Every UI action matched the API read-back for text and state.
