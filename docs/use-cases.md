# Use-case specifications (W1 Translate, W2 Review)

Weblate 2026.11.2, SQE fixture: project *SQE Translation Test* (private, translation review on), component *SQE
Interface Strings*, Spanish translation, five strings with the flag `max-length:20` and the enforced check
`max-length`. N = 20 is the quality-check limit, H = 10·(N+100) = 1200 the hard limit (BR-01). States: 0 Empty,
10 Needs editing, 11 Needs rewriting, 12 Needs checking, 20 Translated (shown as *Waiting for review* when review is
on), 30 Approved.

Actors:
- **Translator** `sqe_translator`: team *Translate*.
- **Reviewer** `sqe_reviewer`: team *Review*.
- **Non-member** `sqe_outsider`: no team.
- **Anonymous visitor.**
- **Weblate**: the system.

Every flow is automated in Playwright (`tests/team/browser/specs/ucNN.spec.js`; the test names start with the flow
ID: *main*, *A1*, *A2*, *E1*, *E2*). Each test arranges its start state through the REST API, acts only through
the browser, and checks the postcondition by reading the string back through the API. Results:
[browser-testing.md](browser-testing.md).

Owners (test plan §F): UC-01 and UC-02 Student 1, UC-03 and UC-04 Student 2, UC-05 and UC-06 Student 3. All six
specifications and their Playwright flows were prepared in Phase 05, in the suite Student 3 set up, and committed by
Student 3 (`a72a6d2`); Students 1 and 2 approved the work in chat on 2026-11-28, and each owner must be able to
explain and rerun their two use cases in the viva.

---

## UC-01 Translate an untranslated string (W1)

| | |
|---|---|
| Actor | Translator |
| Requirements / rules | FR-01, FR-02, FR-03, FR-04; BR-01, BR-04 |
| Preconditions | The translator is signed in and member of *Translate*; the string *Welcome* is untranslated (state 0); review is on |
| Trigger | The translator opens *Welcome* in the editor |
| Main flow | 1. Weblate shows the source text, an empty text box, the *Needs editing* checkbox and the save buttons. 2. The translator types *Bienvenido* (10 characters, within N). 3. The translator clicks **Save and stay**. 4. Weblate stores the text and shows the string again. |
| Postconditions (main) | *Welcome* = "Bienvenido", state 20 (*Waiting for review*); the other strings are unchanged |
| A1 Save and continue | At step 3 the translator clicks **Save and continue**: the string is stored as in the main flow and the editor opens the next string (*Save changes*, position 2/5) |
| A2 Needs editing | Before step 3 the translator ticks **Needs editing**: the string is stored with state 10 |
| E1 Text over H | At step 2 the translator enters 1201 characters: Weblate refuses the save with "Translation text too long!" (page and field), the text stays in the box, and the stored string is unchanged (state 0, empty) |
| E2 Empty text | The translator saves with an empty box: nothing is stored and the string stays untranslated (state 0); BR-04 (empty text means state 0) |

## UC-02 Correct a translation that was sent back (W1 after W2)

| | |
|---|---|
| Actor | Translator |
| Requirements / rules | FR-01, FR-02, FR-05, FR-10, FR-12; BR-01, BR-03, BR-04 |
| Preconditions | Signed in; *Welcome* = "Bienvenid", state 10 (sent back by a reviewer) |
| Trigger | The translator opens *Welcome* |
| Main flow | 1. Weblate shows the text with **Needs editing** ticked. 2. The translator corrects the text to *Bienvenido*. 3. The translator clears **Needs editing** and clicks **Save and stay**. |
| Postconditions (main) | *Welcome* = "Bienvenido", state 20 |
| A1 Keep Needs editing | After step 2, Weblate's editor has already cleared the tick, because the text was edited (observed, OBS-14). The translator ticks **Needs editing** again and saves: state 10, new text |
| A2 Identical re-save | The translator saves without changing anything: the text and state stay the same and **no new history entry** is created (FR-05) |
| E1 Over N | The translator enters 21 characters and saves: the text is stored but the enforced check moves the state to 11 (*Needs rewriting*) and the check "Maximum length of translation" is shown (BR-01) |
| E2 Approved meanwhile | While the translator edits, a reviewer approves another text. The save is refused with an error, and the string keeps the reviewer's approved text (state 30). FR-12 and BR-03 work together here. |

## UC-03 Approve a translation (W2)

| | |
|---|---|
| Actor | Reviewer |
| Requirements / rules | FR-07, FR-08, FR-09, FR-02; BR-01, BR-02 |
| Preconditions | The reviewer is signed in and member of *Review*; *Welcome* = "Bienvenido", state 20; review is on |
| Trigger | The reviewer opens *Welcome* |
| Main flow | 1. Weblate shows the text and the review choices *Needs editing*, *Waiting for review*, *Approved*. 2. The reviewer selects **Approved**. 3. The reviewer clicks **Save and stay**. |
| Postconditions (main) | *Welcome* = "Bienvenido", state 30 |
| A1 Edit while approving | The reviewer also changes the text to *Bienvenida* (within N): stored text and state 30 |
| A2 Save and continue | The reviewer approves with **Save and continue**: state 30 and the next string opens |
| E1 Review turned off | With project review off, the editor offers **no Approved choice** (only *Needs editing*); the string stays at 20 (BR-02 condition A) |
| E2 Over N while approving | The reviewer approves a 21-character text: Weblate stores it but the enforced check sets state 11, not 30, and shows the check (BR-01 over BR-02) |

## UC-04 Send a translation back for editing (W2)

| | |
|---|---|
| Actor | Reviewer |
| Requirements / rules | FR-10, FR-12, FR-03; BR-03, BR-04 |
| Preconditions | Signed in as reviewer; *Welcome* = "Bienvenido" in the state each flow names |
| Trigger | The reviewer opens *Welcome* |
| Main flow | 1. *Welcome* is at state 20. 2. The reviewer selects **Needs editing**. 3. The reviewer saves. |
| Postconditions (main) | State 10, text unchanged |
| A1 From approved | Start at state 30, select **Needs editing**: state 10 |
| A2 Back to waiting | Start at state 30, select **Waiting for review**: state 20 |
| E1 Changed meanwhile | While the reviewer has the editor open, someone else saves *Hola*. The reviewer's save is refused with an error, and the string keeps *Hola*, state 20 (FR-12). |
| E2 Text over H | The reviewer sends back with 1201 characters: refused with "Translation text too long!", the string unchanged (BR-01) |

## UC-05 Try to change an approved string (W1 against BR-03)

| | |
|---|---|
| Actor | Translator (A1: reviewer; E2: anonymous visitor) |
| Requirements / rules | FR-06, FR-11; BR-02, BR-03 |
| Preconditions | *Welcome* = "Bienvenido", state 30; review on |
| Trigger | The translator opens *Welcome* |
| Main flow | 1. Weblate shows "Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed." 2. Both save buttons and the review choices are disabled. |
| Postconditions (main) | Nothing can be saved; *Welcome* unchanged (state 30) |
| A1 Reviewer | A reviewer edits the same string and saves (keeping *Approved*): allowed, new text, state 30 |
| A2 Review turned off | With review off, the translator may edit the approved string; after saving it is *Translated* (20) |
| E1 Forced submission | The translator re-enables the disabled button (browser developer tools) and submits: the **server** refuses with an error and the string is unchanged (state 30) |
| E2 Anonymous visitor | An anonymous visitor opening the editor URL of the private project gets no editor; the string is unchanged |

## UC-06 Save an over-length translation and correct it (usability task)

| | |
|---|---|
| Actor | Translator |
| Requirements / rules | FR-02, FR-03, FR-06 (E2), NFR-02 (usability); BR-01 |
| Preconditions | Signed in; *Welcome* untranslated |
| Trigger | The translator opens *Welcome* |
| Main flow | 1. The translator types 21 characters; the counter shows 21/20. 2. The translator saves. 3. Weblate stores it as *Needs rewriting* (11) and shows the check "Maximum length of translation". 4. The translator shortens the text to 20 characters and saves again. |
| Postconditions (main) | *Welcome* = 20 characters, state 20 |
| A1 Exactly N | 20 characters at the first attempt: state 20 directly |
| A2 Keyboard only | Without a mouse: focus the text box, type, save with **Ctrl+Enter**: state 20 (keyboard accessibility) |
| E1 Over H | 1201 characters: refused with "Translation text too long!", unchanged |
| E2 Session expired | The session ends while the translator types; the save is not stored and the translator must sign in again (the page offers *Sign in*); the string is unchanged |

---

**Coverage.** The six use cases cover all four business rules and FR-01 to FR-12. Each has a main flow, two
alternative flows and two exception flows, so 30 automated flows in total.
