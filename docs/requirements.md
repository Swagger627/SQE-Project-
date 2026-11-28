# Functional requirements

12 requirements: **6 for W1** (FR-01 to FR-06) and **6 for W2** (FR-07 to FR-12). Each one describes behaviour
of the pinned Weblate 2026.11.2 on the SQE fixture (project `sqe-translation-test`, component
`sqe-interface-strings`, Spanish, 5 strings with `max-length:20`, enforced check `max-length`, review on).

- Rules: [business-rules.md](business-rules.md).
- Function IDs (Fxx): [test-basis.md §5](test-basis.md#5-server-side-function-inventory-and-white-box-scope).
- Planned tests and status: [traceability.md](traceability.md).

**Basis.** *Source* = behaviour read in the pinned source and seen in a Phase 01B probe. *Source only* = read
in the source but not yet observed. *Assumption* = a project decision (listed in
[test-basis.md §3](test-basis.md#3-assumptions-and-justifications)).

**Priority.** H = linked to a High risk; M = otherwise.

## W1: Translate a string (actor: Translator `sqe_translator`, project team *Translate*)

| ID | Requirement | Preconditions | Inputs | Expected behaviour | Postconditions | Pri. | Basis and source | BR | Verification |
|---|---|---|---|---|---|---|---|---|---|
| FR-01 | A translator can save a valid translation of an untranslated string | Unit in state 0. Text length L with 1 ≤ L ≤ N (20). Translator signed in or has a token. | API `PATCH /api/units/{id}/` `{"target":[text],"state":20}`; UI editor text box + **Save** | API 200; UI shows the text, no failing checks | Unit text = input, state 20; API and UI show the same text and state; no new unit | H | Source: F02, F03, F04, F09, F14; UI F05, F06, F08 | BR-04 | Unit, API (EP), Playwright UC-01, read-back |
| FR-02 | Text over the quality-check limit N is saved but marked *Needs rewriting* | Unit editable; N < L ≤ H (1200) | as FR-01 with longer text | API 200; UI: "The translation has been saved, however there are some newly failing checks: … Maximum length of translation", check marked *Enforced* | Text stored, **state 11**, failing check `max-length` | H | Source: F21, F09 (L3399-3420), F06 | BR-01 | Unit, API (BVA 19/20/21), decision table DT-04, Playwright UC-06 |
| FR-03 | Text over the hard limit H = 10 × (N + 100) is refused | Unit editable; L > H | as FR-01 | API **400** `{"attr":"target","detail":"Translation text too long!"}`; UI error with the same text | Text and state **unchanged** | H | Source: F13, F14, F15, F04, F08 | BR-01 | Unit, API (BVA 1199/1200/1201), Playwright UC-06 |
| FR-04 | A write whose text and state do not agree, or whose state may not be set manually, is refused | Unit editable | `state` ∈ {0, 10, 11, 12, 20, 30, 100, not an enum value, missing} × target {empty, non-empty} | 400 with the message of the failing check (BR-04 table) | Text and state unchanged | M | Source: F02 L4871-4894, F03, F25 | BR-04 | Unit, API (EP, one invalid value per test), decision table DT-03 |
| FR-05 | Repeating the same save changes nothing and creates no duplicate | FR-01 done | Identical request sent again | API 200 | Same text and state; unit count unchanged (5); no second change entry for the unchanged edit | M | Source; change entries observed in Phase 03: no new entry for an identical save or approval (F22 L2605-2613 returns `False` when nothing changed; F06 L1001-1005) | BR-04 | API repeated-request tests with read-back; Playwright alternative flow |
| FR-06 | Users without edit rights cannot save translations | Unit in any state | Anonymous request; signed-in user who is not in a project team (fixture user `sqe_outsider`) | Anonymous API PATCH **401**; private project hidden from non-members (**404**); UI offers no editor | Unit unchanged | H | Source (anonymous 401 and 404 observed); non-member observed in Phase 03 with `sqe_outsider` (404) (F19, F26 role engine, private access control) | BR-03 | Role-based API and Playwright tests (security access matrix) |

## W2: Review a translation (actor: Reviewer `sqe_reviewer`, project team *Review*; same unit as W1)

| ID | Requirement | Preconditions | Inputs | Expected behaviour | Postconditions | Pri. | Basis and source | BR | Verification |
|---|---|---|---|---|---|---|---|---|---|
| FR-07 | A reviewer can open a translated unit and see its text and review state | Unit in state 20 after W1 | API `GET /api/units/{id}/`; UI editor | API 200 with the `target` and `state` written by W1. UI shows *Review state*: Needs editing / Waiting for review / Approved. | No change | M | Source: F07 (L789-825), API read | - | API read-back, Playwright UC-03 |
| FR-08 | A reviewer can approve a translated unit | Review on; unit in state 20 with text | API `{"target":[text],"state":30}`; UI *Approved* + **Save** | API 200 | **State 30**, text unchanged; API and UI agree | H | Source: F02 L4900-4903, F17, F20, F08 | BR-02 | Unit (MC/DC A, B), API, decision table DT-01, Playwright UC-03 |
| FR-09 | Approval is refused unless review is on **and** the user has review permission | Unit with text | Translator requests state 30; or review turned off on the project | API **400**: "You do not have permission to approve translations." or "Translation reviews are turned off."; UI offers no *Approved* option to translators | State and text unchanged | H | Source: F17 L795-815, F19 L725-728 | BR-02 | DT-01 (all 4 combinations), MC/DC, API, role-based Playwright |
| FR-10 | A reviewer can send a translation back for editing, and the translator can then correct it | Unit in state 20 or 30 | Reviewer sets state 10 (UI *Needs editing*); translator saves corrected text with state 20 | API 200 for both | State 10 after send-back, then 20 after the fix; text as last saved | M | Source (probe and UI) | BR-04 | State-transition tests (API), Playwright UC-04 and UC-02 |
| FR-11 | Only reviewers can change an approved unit while review is on | Unit in state 30; review on | Translator: new text, or a state change (10/20); Reviewer: new text (state 30), or state 20/10/0 | Translator: API **403** "Only reviewers can change approved strings…"; UI save buttons disabled, *Review state* fixed. Reviewer: API 200. | Translator: unit unchanged. Reviewer: as requested (BR-01 still applies) | H | Source: F18 L845-854, F02 L4896-4898, F07 | BR-03 | DT-02, **MCC and MC/DC**, state-transition tests, API, Playwright UC-05 |
| FR-12 | A save based on an outdated review state is refused instead of silently overwriting it | Editor opened, then another user changes the unit's review state (for example approves it) | UI save from the outdated editor | UI error "The review state of this string has changed from … to … while you were editing it. Reload the editor and review your changes before saving." With review on, state 20 is labelled *Waiting for review*. | Newer state kept; nothing overwritten | H | Source; observed in Phase 03 through the editor form (F08 L894-899, F11, F10) | BR-03, BR-04 | Unit (F11, F10), Playwright exception flow (two browser contexts). Phase 05: stale saves refused in UC-02-E2 / UC-04-E1 through the text-conflict check; a state-only browser flow is still open |

## Non-functional requirements used by the plan

These are not counted among the 12 FRs. They are the targets behind the release criteria and the
assignment's non-functional activities.

| ID | Requirement | Measured by |
|---|---|---|
| NFR-01 | `PATCH /api/units/{id}/` (FR-01): p95 ≤ 500 ms with 1 user and ≤ 1000 ms with 5 users; fewer than 1% unexpected failures | k6 (RC-03) |
| NFR-02 | The editor and review screens have no serious or critical axe-core violations after the fix; keyboard-only completion of W1 is possible | Lighthouse, axe-core, Playwright keyboard test |
| NFR-03 | Session cookie and CSRF settings match secure defaults for a local deployment; dependencies have no known high-severity vulnerabilities without a documented decision | OWASP ZAP passive, pip-audit, source and configuration review |
| NFR-04 | After a dependency failure during a save, the unit holds either the old or the new value and no duplicate change; a retry succeeds | Recovery test |
