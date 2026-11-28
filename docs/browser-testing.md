# Use-case automation, usability and accessibility (Phase 05, Student 3)

Weblate 2026.11.2 (pinned, unmodified except for the documented accessibility fix in §6, which was applied only
for the "after" measurement). Every result below comes from a saved run in `evidence/phase05/` (index:
`evidence/phase05/README.md`). Use-case specifications: [use-cases.md](use-cases.md).

## 1. Objective and requirements

- Automate **every flow** of the six use cases (UC-01 to UC-06: main, 2 alternative, 2 exception flows each), acting
  only through the browser and checking each postcondition by reading the string back (G4).
- Evaluate usability with two task tests (one with a refused value and its correction) and a keyboard-only test, and
  accessibility with axe-core and Lighthouse **before and after one fix** (G8, NFR-02, risk PR-12).
- Requirements covered: FR-01 to FR-12. Rules: BR-01 to BR-04.

## 2. Environment and tools

| Item | Value |
|---|---|
| Browser automation | Playwright 1.65.1 (`@playwright/test`), Microsoft Edge (desktop runs) and Playwright's Chromium (container runs) |
| Accessibility | axe-core 4.14.0 via `@axe-core/playwright` 4.14.0 (rule tags wcag2a, wcag2aa, wcag21a, wcag21aa); Lighthouse 13.6.0 (desktop, 1920×1080) |
| Image | `sqe-weblate-browser:1.65.1` (`docker/browser/Dockerfile`: the pinned Playwright image + `package-lock.json` + scrot) |
| Application | the `sqe-weblate` stack, SQE fixture (private project, review on, 5 strings with `max-length:20`, enforced `max-length` check) |
| Accounts | synthetic `sqe_translator`, `sqe_reviewer`, `sqe_outsider` from the git-ignored accounts file; sign-in happens once, headless, outside the test report (`lib/global-setup.js`); traces and videos are off, so no typed value reaches a report |
| Isolation | before **every** test the fixture is restored through the REST API (all strings untranslated, review on); after a run `scripts/sqe_fixture.py reset` restores and verifies the baseline (result after every run: FIXTURE AT BASELINE) |
| Screenshots | **real full-screen captures of the laptop** (1920×1080, Windows): the test's Edge window is placed over the whole screen and the screen is captured by `scripts/capture-screen.ps1`. A capture is refused unless the test's window is in front, and refused if the text box contains anything other than what the test entered, so no screenshot can show another application or input the test did not make |

Commands: `./scripts/browser.ps1 test -Desktop` (desktop, evidence screenshots), `./scripts/browser.ps1 test`
(container, virtual 1920×1080 screen), `./scripts/browser.ps1 lighthouse` (`$env:SQE_A11Y_LABEL` = before/after).

## 3. Method

Each test (`tests/team/browser/specs/ucNN.spec.js`):
1. arranges the start state through the API as admin (for example *Welcome* = "Bienvenido", state 20);
2. acts **only through the browser** as the actor of the flow (typing, ticking, choosing a review state, saving);
3. checks what the page shows (messages, disabled controls, the next string);
4. reads the string back through the API and compares text **and** state with the postcondition.

In the two
concurrent-change flows (UC-02 E2, UC-04 E1) the *other* user's change is made through the API while the test's
browser has the editor open. The server-side check is the same as for a change from a second browser, and the
timing is exact. (Phase 06 adds PW-FR12-01, where the reviewer acts in a second browser window; §4.)

State codes: 0 Empty, 10 Needs editing, 11 Needs rewriting, 20 Translated / Waiting for review, 30 Approved.
N = 20, H = 1200.

## 4. Use-case flow results (final run: 38 passed, 0 failed, 0 skipped)

Run: `evidence/phase05/03_desktop_run2_final_before_fix.txt`, JUnit `03_junit_final_before_fix.xml`. The same 38
tests passed again in desktop runs 3 and 5 (`08_…`, `11_desktop_run5_final_screenshots.txt`, JUnit `11_junit_run5.xml`),
which were made only to retake the screenshots (§8). Screenshots (from run 5):
`evidence/phase05/screenshots/ucNN/<flow>/NN-*.png`. String: *Welcome* unless stated.

| Test ID | FR | BR | Objective | Precondition (start state) | Input / action | Expected | Actual (observed) | Status | Defect / obs. | Evidence (screenshots) |
|---|---|---|---|---|---|---|---|---|---|---|
| UC-01-M | FR-01 | BR-04 | Translate a string | empty, 0; translator | type "Bienvenido", **Save and stay** | stored "Bienvenido", 20 | stored "Bienvenido", 20; text shown in the editor | PASS | - | uc01/main…/01-03 |
| UC-01-A1 | FR-01 | BR-04 | Save and continue | empty, 0 | type "Bienvenido", **Save and continue** | stored, 20; editor opens string 2/5 | stored, 20; editor shows *Save changes* (checksum of string 2) | PASS | - | uc01/a1…/01 |
| UC-01-A2 | FR-01 | BR-04 | Save as Needs editing | empty, 0 | type, tick **Needs editing**, save | stored, 10 | stored "Bienvenido", 10 | PASS | - | uc01/a2…/01-02 |
| UC-01-E1 | FR-03 | BR-01 | Refuse text over H | empty, 0 | 1201 × "x", save | refused, "Translation text too long!", unchanged | page and field show "Translation text too long!" (counter 1201/20); stored "", 0 | PASS | - | uc01/e1…/01 |
| UC-01-E2 | FR-04 | BR-04 | Empty text | empty, 0 | empty box, save | nothing stored, 0 | stored "", 0 | PASS | - | uc01/e2…/01 |
| UC-02-M | FR-10 | BR-04 | Correct a sent-back string | "Bienvenid", 10; translator | type "Bienvenido", untick **Needs editing**, save | "Bienvenido", 20 | "Bienvenido", 20 (tick was shown before editing) | PASS | - | uc02/main…/01-02 |
| UC-02-A1 | FR-10 | BR-04 | Keep Needs editing | "Bienvenid", 10 | type "Bienvenido" (tick is cleared by Weblate), tick again, save | "Bienvenido", 10 | tick cleared on typing (OBS-14); after re-ticking: "Bienvenido", 10 | PASS | OBS-14 | uc02/a1…/01-02 |
| UC-02-A2 | FR-05 | BR-04 | Identical re-save | "Bienvenid", 10 | save without changes | unchanged, no new history entry | unchanged "Bienvenid", 10; change count equal before/after | PASS | - | uc02/a2…/01 |
| UC-02-E1 | FR-02 | BR-01 | Over N while correcting | "Bienvenid", 10 | 21 × "x", untick, save | stored, 11, check shown | stored 21 × "x", 11; "Maximum length of translation" shown | PASS | - | uc02/e1…/01 |
| UC-02-E2 | FR-12 | BR-03 | Approved meanwhile | "Bienvenid", 10; then (API) "Bienvenida", 30 | type "Bienvenido", save | refused, reviewer's version kept | "The translation of the string has changed meanwhile. Please check your changes."; stored "Bienvenida", 30 | PASS | - | uc02/e2…/01 |
| UC-03-M | FR-08 | BR-02 | Approve | "Bienvenido", 20; reviewer | choose **Approved**, save | "Bienvenido", 30 | "Bienvenido", 30 | PASS | - | uc03/main…/01-03 |
| UC-03-A1 | FR-08 | BR-02 | Edit while approving | "Bienvenido", 20 | type "Bienvenida", **Approved**, save | "Bienvenida", 30 | "Bienvenida", 30 | PASS | - | uc03/a1…/01 |
| UC-03-A2 | FR-08 | BR-02 | Approve with Save and continue | "Bienvenido", 20 | **Approved**, **Save and continue** | 30; next string opens | 30; editor shows string 2/5 | PASS | - | uc03/a2…/01 |
| UC-03-E1 | FR-09 | BR-02 | Review turned off | "Bienvenido", 20; review off (API) | open editor | no Approved choice | no review choices, only **Needs editing**; stored unchanged 20 | PASS | - | uc03/e1…/01 |
| UC-03-E2 | FR-02 | BR-01, BR-02 | Approve over N | "Bienvenido", 20 | 21 × "x", **Approved**, save | stored as 11, not 30 | stored 21 × "x", 11; check shown | PASS | - | uc03/e2…/01 |
| UC-04-M | FR-10 | BR-04 | Send back | "Bienvenido", 20; reviewer | **Needs editing**, save | 10 | "Bienvenido", 10 | PASS | - | uc04/main…/01-02 |
| UC-04-A1 | FR-10 | BR-03 | Send back an approved string | "Bienvenido", 30 | **Needs editing**, save | 10 | "Bienvenido", 10 | PASS | - | uc04/a1…/01 |
| UC-04-A2 | FR-10 | BR-03 | Approved → waiting | "Bienvenido", 30 | **Waiting for review**, save | 20 | "Bienvenido", 20 | PASS | - | uc04/a2…/01-02 |
| UC-04-E1 | FR-12 | BR-03 | Changed meanwhile | "Bienvenido", 20; then (API) "Hola", 20 | **Needs editing**, save | refused, other change kept | "The translation of the string has changed meanwhile. Please check your changes."; stored "Hola", 20 | PASS | - | uc04/e1…/01 |
| UC-04-E2 | FR-03 | BR-01 | Over H while sending back | "Bienvenido", 20 | 1201 × "x", **Needs editing**, save | refused, unchanged | "Translation text too long!"; stored "Bienvenido", 20 | PASS | - | uc04/e2…/01 |
| UC-05-M | FR-11 | BR-03 | Approved string, translator | "Bienvenido", 30; translator | open editor | restriction message, save disabled | "Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed."; both save buttons and the review choice disabled; unchanged 30 | PASS | OBS-06 | uc05/main…/01 |
| UC-05-A1 | FR-11 | BR-03 | Reviewer edits approved | "Bienvenido", 30; reviewer | type "Bienvenida", **Approved**, save | "Bienvenida", 30 | "Bienvenida", 30 | PASS | - | uc05/a1…/01 |
| UC-05-A2 | FR-11 | BR-02, BR-03 | Review off: translator edits | "Bienvenido", 30; review off | type "Bienvenida", save | allowed, 20 | "Bienvenida", 20 | PASS | - | uc05/a2…/01 |
| UC-05-E1 | FR-06, FR-11 | BR-03 | Forced submission | "Bienvenido", 30; translator | re-enable the disabled button (developer tools), type "Cambio forzado", save | server refuses, unchanged | server answers "Only reviewers can change approved strings…"; stored "Bienvenido", 30 | PASS | - | uc05/e1…/01-02 |
| UC-05-E2 | FR-06 | BR-03 | Anonymous visitor | "Bienvenido", 30; not signed in | open the editor URL | no editor | "Page Not Found — The project you are looking for does not exist or is not publicly available." with a **Sign in** button (the private project is not disclosed); no editor; unchanged | PASS | - | uc05/e2…/01 |
| UC-06-M | FR-02 | BR-01 | Over N, then correct | empty, 0 | 21 × "x" (counter 21/20), save; then 20 × "x", save | first 11 with check, then 20 | 11 + "Maximum length of translation"; after correction 20 × "x", 20 | PASS | - | uc06/main…/01-03 |
| UC-06-A1 | FR-02 | BR-01 | Exactly N | empty, 0 | 20 × "x", save | 20 | 20 × "x", 20 | PASS | - | uc06/a1…/01 |
| UC-06-A2 | NFR-02 | - | Keyboard only | empty, 0 | focus by keyboard, type "Bienvenido", **Ctrl+Enter** | saved, 20 | text box focused (focus ring visible), saved "Bienvenido", 20, next string opened | PASS | - | uc06/a2…/01-02 |
| UC-06-E1 | FR-03 | BR-01 | Over H | empty, 0 | 1201 × "x", save | refused, unchanged | "Translation text too long!"; stored "", 0 | PASS | - | uc06/e1…/01 |
| UC-06-E2 | FR-06 | - | Session expired | empty, 0 | type "Bienvenido", session cookie removed, save | not stored; must sign in again | "Permission Denied" page (CSRF verification failed, explains that the session may have expired, offers **Sign in**); typed text lost; stored "", 0 | PASS | OBS-15 | uc06/e2…/01 |

**Flow coverage: 30 / 30 flows automated and passing** (6 main, 12 alternative, 12 exception), each with a
read-back postcondition. All four business rules and FR-01 to FR-12 appear above.

**FR-12 in the browser (audit note).** In UC-02-E2 and UC-04-E1 the other user's change also changes the text,
so Weblate's text-conflict check (F08, `forms.py` L890: "The translation of the string has changed meanwhile")
refuses the stale save before the review-state check runs. These flows therefore prove in the browser that a stale
save is refused and nothing is overwritten, but not FR-12's own message "The review state of this string has
changed …" (F11). That message is verified at unit level only (`F11ValidateReviewState`,
`F08FormClean::test_stale_review_state_*`).

**Closed in Phase 06: FR-12 with a state-only change, two browser windows** (`specs/fr12.spec.js`, desktop run in
Edge, 47 / 47 passed, `evidence/phase06/browser/`). The other user now acts in a second signed-in browser window
and changes only the review state, so the text check passes and FR-12's own check decides.

| Test ID | FR | BR | Precondition | Input / action | Expected | Actual (observed) | Status | Evidence |
|---|---|---|---|---|---|---|---|---|
| PW-FR12-01 | FR-12 | BR-03, BR-04 | "Bienvenido", 20; translator's editor open (`initial_state` 20), text changed to "Bienvenido a SQE" | the reviewer, in a second window, selects **Needs editing** (text unchanged) and saves; then the translator saves | refused with FR-12's message; reviewer's state kept; no change entry | "The review state of this string has changed from Waiting for review to Needs editing while you were editing it. Reload the editor and review your changes before saving." (not the text-conflict message); stored "Bienvenido", 10; change count unchanged | PASS | `fr12/pw-fr12-01…/01-03` |
| PW-FR12-02 | FR-12 | BR-03 | translator's editor open; state changed to 10 meanwhile | reload the editor (as the message says), correct, untick Needs editing, save | saved | editor shows `initial_state` 10 and Needs editing ticked; stored "Bienvenido a SQE", 20 | PASS | `fr12/pw-fr12-02…/01` |

![PW-FR12-01: stale save refused](../evidence/phase06/browser/screenshots/fr12/pw-fr12-01-reviewer-sends-the-string-back-while-the-translat/03-stale-save-refused-with-the-fr-12-message.png)

*Figure 5.7. PW-FR12-01 (Phase 06): the reviewer sent the string back in another window while the translator was
editing; the translator's save is refused with FR-12's review-state message, and the typed text stays in the box
so it can be reviewed.*


### Representative screenshots (real laptop captures, 1920×1080)

![UC-01 E1: text over H refused](../evidence/phase05/screenshots/uc01/e1-text-longer-than-h-1201-is-refused-string-unchanged/01-refused-with-error.png)

*Figure 5.1. UC-01 E1: a 1201-character translation is refused with "Translation text too long!"; the string stays untranslated.*

![UC-03 main: reviewer approves](../evidence/phase05/screenshots/uc03/main-reviewer-selects-approved-and-saves-approved-30/02-approved-selected.png)

*Figure 5.2. UC-03 main: the reviewer selects Approved (review choices Needs editing / Waiting for review / Approved).*

![UC-05 main: approved string protected](../evidence/phase05/screenshots/uc05/main-translator-sees-the-restriction-and-cannot-save/01-restriction-shown-save-disabled.png)

*Figure 5.3. UC-05 main: a translator on an approved string — restriction message, save buttons disabled (BR-03).*

![UC-05 E1: forced submission refused](../evidence/phase05/screenshots/uc05/e1-a-forced-post-from-the-translator-is-refused-by-the-serve/02-server-refused.png)

*Figure 5.4. UC-05 E1: after the disabled button was re-enabled by hand, the server still refuses the change.*

![UC-06 main: over N saved as Needs rewriting](../evidence/phase05/screenshots/uc06/main-21-characters-are-saved-as-needs-rewriting-then-correct/02-saved-as-needs-rewriting-with-the-check.png)

*Figure 5.5. UC-06 main: 21 characters are stored as Needs rewriting and the check "Maximum length of translation" explains why.*

![UC-06 E2: expired session](../evidence/phase05/screenshots/uc06/e2-the-session-expired-the-save-is-not-stored-and-the-user-m/01-after-save-with-an-expired-session.png)

*Figure 5.6. UC-06 E2: saving after the session expired leads to a "Permission Denied" page with a Sign in link; the typed text is lost (OBS-15).*

## 5. Usability evaluation

### 5.1 Task tests (`specs/usability.spec.js`, `evidence/phase05/05_usability.json`)

| Task | Steps (user actions) | Errors met | Success | Time on task (automated) | Feedback |
|---|---|---|---|---|---|
| UT-01 Translate *Welcome* | 3 (open, type, save) | 0 | yes | 1.6 s (run 5); 2.2 s (run 4) | counter "10/20" visible while typing |
| UT-02 Translate *Welcome* with a too-long first attempt (26 characters), then correct it | 6 (open, type, save, correct, untick, save) | 1 | yes | 2.5 s, feedback after 1.6 s (run 5); 2.4 s, feedback after 1.5 s (run 4) | counter showed **26/20** before saving; after saving the string is stored as *Needs rewriting* and the panel names the check "Maximum length of translation"; correcting to 10 characters → *Translated* |

The times are those of the automated run (no thinking time); they show the number of round trips, not human speed.
They exclude the evidence screenshots taken during the task (`captureMsExcluded` in `05_usability.json`: 3.6 s and
6.6 s in run 5). The first version of this table (2.5 s and 4.0 s) could not be traced to a saved run, and the
saved run-2 file (`05_usability_run2_includes_capture_time.json`, 3.4 s and 5.9 s) included screenshot time; both
were replaced by the corrected measurement (§8).

### 5.2 Keyboard-only test (UC-06 A2)

The text box can be reached and used without a mouse; the focus ring is visible (Figure in
`uc06/a2…/01-typed-with-the-keyboard-focus-visible.png`); **Ctrl+Enter** saves and moves to the next string.
Result: PASS.

### 5.3 Usability findings

| ID | Finding | Evidence | Severity (usability) | Recommendation |
|---|---|---|---|---|
| OBS-14 | Editing the text of a *Needs editing* string clears the **Needs editing** tick automatically; a translator who wants to keep the string flagged must tick it again | UC-02 A1 | Low (intended convenience, but surprising) | Show a hint when the tick is cleared automatically |
| OBS-15 | When the session expires during editing, saving shows a technical "Permission Denied / CSRF verification failed" page and the typed text is lost | UC-06 E2 | Medium (data loss for the user, though nothing wrong is stored) | Keep the typed text (for example in the browser) or redirect to sign-in and back |
| OBS-16 | Over-length text (over N) is **accepted** and stored as *Needs rewriting*: the counter (26/20) warns before saving, but the save is not blocked; only the check panel explains it afterwards | UC-06 main, UT-02 | Low (by design, BR-01) | Show the limit message next to the text box before saving |
| OBS-06 | For a translator on an approved string the save buttons are disabled but the text box stays editable | UC-05 main | Low | Make the text box read-only too |

## 6. Accessibility evaluation

### 6.1 axe-core before and after the fix (WCAG 2.0/2.1 A and AA rules)

Evidence: `evidence/phase05/axe/before/`, `axe/after/` (full JSON per screen and `summary.json`).

| Screen | Violations before (rule: elements) | Violations after | Change |
|---|---|---|---|
| A11Y-01 sign-in (anonymous) | link-in-text-block: 2 | link-in-text-block: 2 | not part of the fix (control) |
| A11Y-02 translation overview | aria-required-children: 1; list: 1; listitem: 1 | same | not part of the fix (control) |
| A11Y-03 editor, translator (W1) | **link-name: 6**; list: 1 | list: 1 | **link-name fixed** |
| A11Y-04 editor with "too long" error | **link-name: 6**; list: 1 | list: 1 | **link-name fixed** |
| A11Y-05 editor, reviewer (W2) | **link-name: 5**; list: 1 | list: 1 | **link-name fixed** |
| A11Y-06 editor, approved-string notice | **link-name: 5**; list: 1 | list: 1 | **link-name fixed** |

### 6.2 Lighthouse scores before and after (desktop, 1920×1080)

Evidence: `evidence/phase05/lighthouse/before/`, `lighthouse/after/` (HTML and JSON reports, `summary.json`).

| Screen | Accessibility | Best practices | Performance | SEO | Failing accessibility audits after the fix |
|---|---|---|---|---|---|
| Sign-in | 93 → 93 | 74 → 74 | 100 → 100 | 63 → 63 | heading-order, link-in-text-block, landmark-one-main |
| Editor, translator | **88 → 91** | 59 → 59 | 100 → 100 | 61 → 61 | heading-order, list, target-size, landmark-one-main |
| Editor, reviewer | **88 → 91** | 59 → 59 | 100 → 100 | 61 → 61 | heading-order, list, target-size, landmark-one-main |
| Translation overview | 86 → 86 | 70 → 70 | 100 → 100 | 100 → 100 | aria-required-children, heading-order, list, listitem, landmark-one-main |

Performance 100 reflects a local server without network throttling; it is not a performance test (Phase 06 measures
latency with k6).

### 6.3 The fix (one screen: the translation editor)

**Problem.** In the editor's *Nearby strings* table every row links its translation cell to that string. For an
untranslated string the cell is empty, so the link has **no accessible name**: a screen-reader user hears only
"link" for each untranslated row, the rows a translator needs most (WCAG 2.4.4, 4.1.2). A hidden helper link used by
the machine-translation script has no name either.

**Fix.** Weblate's Docker deployment puts the `customize` app first in `INSTALLED_APPS` (`settings_docker.py`), so a
template placed in `/app/data/python/customize/templates` overrides the built-in one — a supported customization
that leaves the pinned source unchanged. Two one-line changes (`deploy/weblate/a11y-fix/`, applied with
`deploy/weblate/docker-compose.a11y-fix.yml`):

```diff
--- upstream/weblate/weblate/templates/snippets/embed-units.html
+++ deploy/weblate/a11y-fix/templates/snippets/embed-units.html
@@ -125,6 +125,7 @@
           <a href="{{ unit.translation.get_translate_url }}{{ unit_query }}">
             {% format_unit_target unit search_match=search_query %}
+            {% if not unit.target %}<span class="visually-hidden">{% translate "Not translated yet" %}</span>{% endif %}
           </a>
--- upstream/weblate/weblate/templates/translate.html
+++ deploy/weblate/a11y-fix/templates/translate.html
@@ -1088,6 +1088,7 @@
        id="js-translate"
+       aria-label="{% translate "Machine translation services" %}"
        data-services="{{ machinery_services }}"></a>
```

**Result.** link-name violations on the four editor screens: 6/6/5/5 → **0**; Lighthouse accessibility of the editor
88 → **91**; the two screens the fix does not touch are unchanged (control). The visual page is unchanged (the
added text is visually hidden). After the measurement the standard deployment was restored
(`docker compose -f deploy/weblate/docker-compose.yml up -d weblate`), so all other tests run on unmodified Weblate.

![Editor audited before the fix](../evidence/phase05/screenshots/a11y/a11y-03-editor-translator-w1/01-a11y-03-editor-translator-audited.png)

*Figure 5.7. The translator's editor audited by axe-core (before the fix): the Nearby strings links of the four
untranslated rows have no accessible name. The page looks identical after the fix; the difference is in the
accessibility tree (§6.1, §6.2).*

### 6.4 Remaining accessibility findings (not fixed in this phase)

| Rule (WCAG) | Screen(s) | Impact | W1/W2 relevance | Recommendation |
|---|---|---|---|---|
| list (1.3.1) | all editor screens, overview | serious | low: breadcrumb `<ol>` contains non-`<li>` children | wrap breadcrumb items in `<li>` |
| link-in-text-block (1.4.1) | sign-in | serious | low | underline links in text |
| aria-required-children, listitem (1.3.1) | translation overview | critical / serious | medium: the tab list used to reach the strings | give the tab list `tab` children |
| heading-order, landmark-one-main (best practice) | all | moderate | low | add a `<main>` landmark, start headings at h1 |
| target-size (2.5.8, AA in WCAG 2.2) | editor | moderate | medium: small editor buttons | enlarge the special-character buttons |

## 7. Defects and observations

No new product defect was found by the browser tests; all business rules behaved as specified in the browser and
on the server. New observations: OBS-14, OBS-15, OBS-16 (§5.3) and the remaining accessibility findings (§6.4).

## 8. Failed attempts and corrections (kept as evidence)

| What happened | Correction |
|---|---|
| ES-module packages were not found when the suite ran from the read-only repository mount | The suite runs from the folder that holds `node_modules` (`/opt/sqe/suite`) |
| My expectations were wrong in four places: "Save changes" is always visible in the nearby table (weak check), two inputs end in `_checksum`, Weblate clears the Needs-editing tick on edit (UC-02 A1, now OBS-14), and a cleared session gives a "Permission Denied" page, not a redirect (UC-06 E2, now OBS-15) | Each assertion now checks the real behaviour (the editor's own checksum; the observed messages) |
| Screenshots: first page-only images, then a virtual screen; the user asked for real laptop screenshots without the taskbar | Desktop mode with Windows screen capture; the window covers the whole screen; pointer parked; invisible window borders compensated |
| Desktop run 1: keystrokes from the person at the laptop entered the text box of one test (1204 instead of 1201 characters); that screenshot was discarded | The capture now refuses to save if the text box differs from what the test entered; runs are announced so the laptop is not used |
| Desktop run 1: UC-06 A2 failed because the keyboard save did not reset that check (my test error) | Fixed; final run 38/38 (`02_desktop_run1_failed_uc06a2.txt` kept) |
| The first fix removed 5 of 6 unnamed links; Lighthouse's score did not change because one hidden link remained | The editor template override names that link too; final result 0 |
| The fixture reset after a run waited 10 minutes: its "is Weblate up?" check treated HTTP 429 (anonymous rate limit, OBS-11) as unreachable | `scripts/sqe_fixture.py` now accepts 401/403/429 as "up" |
| The run-2 screenshots had Windows 11's rounded window corners, with the desktop visible in the corner pixels; the team asked for square, real full-screen captures | `capture-screen.ps1` turns off rounding and the border for the captured window only. Desktop run 3 (38/38) retook them, but its longer wait after the Alt key let Edge show a "Settings and more (Alt+F)" tooltip in 49 images; the wait was moved before the key press and desktop run 5 (38/38) retook them cleanly. Run-2 and run-3 logs are kept; the screenshots now in `screenshots/` are from run 5 (use cases, accessibility before, usability) and from the after-fix run 3b (accessibility after) |
| Usability time on task included the screenshot captures taken inside the timed task, and the times first written here did not match the saved file | The spec subtracts capture time and records it separately; usability run 4 and run 5 measured the corrected times (§5.1) |
| My first run-3 attempt stopped at once: its log path was relative and the run script changes directory | Fixture reset, rerun with an absolute path |
| Clearing the screenshot folder before the usability run deleted the after-fix accessibility screenshots of run 3 | The after-fix run was repeated (3b: fix applied, 6/6 passed, axe identical, Weblate reverted) |

## 9. Traceability

All 12 FRs now have passing **browser** tests in addition to unit and API tests (table in §4; matrix in
[traceability.md](traceability.md)). The non-functional tests of Phase 06 (security, performance, recovery,
docs/security-testing.md and docs/performance-recovery.md) and the state-only FR-12 flow (§4) have since passed;
the requirement statuses are updated in traceability.md.

## 10. FINAL REPORT READINESS

| Item | Status |
|---|---|
| Required tables | Use-case specifications (use-cases.md), 30-flow result table (§4), usability tasks and findings (§5), axe and Lighthouse before/after and remaining findings (§6) — complete |
| Screenshots | 60 real full-screen laptop captures (1920×1080, square, no taskbar): 54 from desktop run 5 + 6 from the after-fix run 3b (`evidence/phase05/screenshots/`); 7 selected figures embedded above |
| Real outputs | Playwright run logs, JUnit XML, axe JSON (full), Lighthouse HTML/JSON reports, usability JSON |
| Graphs / diagrams | Before/after tables (§6); no chart needed beyond them |
| Missing evidence | None for this phase |
