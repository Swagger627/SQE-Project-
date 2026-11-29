# Risk register

Likelihood (L) and impact (I) are scored 1-5; score = L × I.

| Band | Score |
|---|---|
| Low | 1-4 |
| Medium | 5-9 |
| High | 10-16 |
| Critical | 20-25 |

The level decides the technique and the depth:
- **D3 (deep)** for High: every applicable technique, full combinations, read-back after every request.
- **D2** for Medium: the main technique plus negative cases.
- **D1** for Low: smoke checks.

Observations OBS-xx stay observations until triage confirms a defect ([progress-log.md §4](progress-log.md#4-defect-triage-policy)).

## 1. Product risks

| ID | Risk | FR | Cause | Consequence | L | I | Score | Level |
|---|---|---|---|---|---|---|---|---|
| PR-01 | A user without review rights approves a translation, or approval works while review is off | FR-08, FR-09 | BR-02 is checked in several places: API F02, UI F07/F08, permission F17, review setting F20 | Unchecked text is published as approved | 2 | 5 | 10 | High |
| PR-02 | A translator changes an approved translation | FR-11 | The BR-03 compound condition in F18 (3 conditions, short circuit); the UI only disables buttons (OBS-06) | Reviewed text is silently replaced | 2 | 5 | 10 | High |
| PR-03 | An invalid text/state combination is stored (e.g. text with state 0, manual state 11) | FR-04 | Checks are split between the serializer and the view (OBS-01, OBS-09) | Wrong statistics and states; broken review queues | 2 | 4 | 8 | Medium |
| PR-04 | The length rule is applied wrongly: over-length text counted as translated, or valid text refused | FR-02, FR-03 | Two-level rule (check at N, hard limit at 10·(N+100)), enforced-check revert, `allow_stored` exception (OBS-03) | Truncated or overflowing UI text in products that use the translations | 3 | 4 | 12 | High |
| PR-05 | The UI or API shows a different text or state from what is stored | FR-01, FR-07 | The API returns 200 while the stored state differs from the requested one (OBS-02); cached statistics | Reviewers act on wrong information | 3 | 3 | 9 | Medium |
| PR-06 | Repeated identical saves create duplicate units or change entries, or flip the state | FR-05 | Retries and double submits from the UI or API | Noisy history; wrong review state | 2 | 3 | 6 | Medium |
| PR-07 | A saved translation is lost: it exists in the database but not in the file, or the reverse | FR-01, FR-10 | Pending changes are written to the PO file later (Phase 01B finding); background commit | Lost work after a restart or file reload | 2 | 5 | 10 | High |
| PR-08 | Conflicting edits: a stale editor overwrites a reviewer's decision | FR-12 | Two users work on the same unit; the state check (F10, F11) applies only to the UI form | An approved string is reverted unnoticed | 3 | 4 | 12 | High |
| PR-09 | A review setting (project review, per-language workflow settings) changes the rule outcome unexpectedly | FR-09, FR-11 | `enable_review` (F20) combines two settings | Approval or protection silently disabled | 3 | 3 | 9 | Medium |
| PR-10 | Saving a translation is too slow when several users work at once | FR-01 | Row locks (F10 `select_for_update`), checks run on save, one laptop | Editors time out; unusable review sessions | 2 | 3 | 6 | Medium |
| PR-11 | A dependency failure during a save (database or cache unavailable) leaves a partial or duplicated change | FR-01, FR-05 | Multi-step save (F09, F22); Celery tasks | Inconsistent unit after recovery | 2 | 4 | 8 | Medium |
| PR-12 | The editor's error messages and review controls are not accessible or not understandable | FR-02, FR-03, FR-08 | Complex editor page; colour-only cues; a third-party UI | Translators cannot see why text was refused | 3 | 3 | 9 | Medium |
| PR-13 | A security control is weak: session cookie flags, CSRF, private-project leakage, vulnerable dependencies | FR-06 | Local HTTP deployment; a large dependency tree | Unauthorised access to private translations | 2 | 4 | 8 | Medium |

## 2. Project risks

| ID | Risk | Cause | Consequence | L | I | Score | Level |
|---|---|---|---|---|---|---|---|
| PJ-01 | The 100% white-box scope is too large to finish | 22 in-scope functions (about 229 V(G)); F02, F09, F19 and F22 contain branches for other features (2FA, contributor agreements, billing, propagation) | Coverage gate missed; unjustified gaps | 4 | 4 | 16 | High |
| PJ-02 | Laptop resources run out when Weblate, SonarQube, tests and browsers run together | One shared laptop (15.2 GB RAM, Docker VM 7.9 GB) | Crashes and slow runs; lost time | 3 | 3 | 9 | Medium |
| PJ-03 | CI resources are too limited for SonarQube plus mutation on every PR | Private repository with plan-limited GitHub-hosted minutes | Gate disabled or not run | 3 | 3 | 9 | Medium |
| PJ-04 | The topic change is not accepted in time | The project was restarted after the registration window | Rework or penalty | 2 | 4 | 8 | Medium |
| PJ-05 | Uneven workload or unavailable members on a shared laptop | Student 1's area is the largest (estimation); one machine | Late work; commit history not reflecting the real authors | 3 | 3 | 9 | Medium |

## 3. 5 × 5 matrix

| L \ I | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | | | | | |
| **4** | | | | **PJ-01** | |
| **3** | | | PR-05, PR-09, PR-12, PJ-02, PJ-03, PJ-05 | **PR-04, PR-08** | |
| **2** | | | PR-06, PR-10 | PR-03, PR-11, PR-13, PJ-04 | **PR-01, PR-02, PR-07** |
| **1** | | | | | |

**Highest risks:** project risk PJ-01 (16); product risks PR-04 and PR-08 (12), then PR-01, PR-02 and PR-07 (10).

## 4. Mitigation, technique, depth and owner

| ID | Mitigation | Technique (where it fits) | Depth | Owner | Residual-risk evaluation (at completion) |
|---|---|---|---|---|---|
| PR-01 | Test every combination of A and B through the API and the UI; unit test F17, F20 and F02 L4900-4903 | Decision table DT-01, MC/DC, role-based API and Playwright tests, mutation CMO-2 | D3 | S2 (API), S1 (unit), S3 (Playwright) | Low if DT-01 and the access checks all pass |
| PR-02 | Exercise all 8 combinations of DT-02, UI plus a forced POST | MCC and MC/DC on F18, state transitions D06, Playwright UC-05 (E1 forced POST), mutation CMO-2 | D3 | S1, S2, S3 | Low if DT-02 passes and every forced change is refused |
| PR-03 | Test every state value and both text classes, one invalid value per test | EP, DT-03, state-transition disallowed cases, branch coverage of F02/F03 | D2 | S2, S1 | - |
| PR-04 | Boundaries at N and H, enforced check on and off, stored-text exception | 3-point BVA, DT-04, branch coverage F12-F16, F21, mutation CMO-1, Playwright UC-06 | D3 | S2, S1, S3 | Low if all boundary cases and CMO-1 mutants are killed |
| PR-05 | Read back the unit after every request; compare API and UI | API integration read-back, Playwright postconditions; OBS-02 triage | D2 | S2, S3 | - |
| PR-06 | Send each state-changing request twice | Repeated-request API tests (FR-05) | D2 | S2 | - |
| PR-07 | Verify the file and database after saves; check `needs_commit` handling | API integration with PO-file read-back (fixture `file_translations`), recovery test | D3 | S2, S3 | Medium until the recovery test passes |
| PR-08 | Two concurrent editors (two browser contexts); unit tests of F10 and F11 | State-transition tests, Playwright exception flows UC-02 E2 and UC-04 E1, unit tests | D3 | S1, S3 | Low if stale saves are always refused |
| PR-09 | Toggle the review settings in tests and restore them | DT-01 R3/R4, DT-02 R3/R4, MCC on F20 | D2 | S1, S2 | - |
| PR-10 | Measure p95 against NFR-01 | k6, 1 and 5 users, 2 runs each, 60 s+ | D2 | S3 | - |
| PR-11 | Make the database unavailable before the write commits (test double), restore, retry, check for no duplicates | Recovery test | D2 | S3 | - |
| PR-12 | Audit the editor and review screens; fix one screen | Lighthouse, axe-core, keyboard test (UC-06 A2) | D2 | S3 | - |
| PR-13 | Passive scan while the workflows run; review the configuration and source | OWASP ZAP passive, pip-audit, Playwright access matrix | D2 | S3 | - |
| PJ-01 | Scope fixed by the function inventory; start white-box first; Student 2 helps with API-level functions; justify each uncovered line; a weekly coverage figure per function | Coverage measurement per function (test-basis §5) | - | S1 (S2 helps) | - |
| PJ-02 | Run heavy tools one at a time; stop the stack when idle; record resources | - | - | All | - |
| PJ-03 | Limit CI mutation to the in-scope modules; cache the test image; measure minutes | - | - | S1 | - |
| PJ-04 | Ask the instructor about the topic change and record the answer | - | - | All | - |
| PJ-05 | Effort log per member; each member commits their own work | Weekly monitoring | - | All | - |

**Depth for High risks (D3).** Every combination in the relevant decision table; boundaries on both sides of
every limit; read-back after success **and** refusal; UI and API both; mutation operators aimed at the rule;
the risk is closed only by an exit criterion ([release-criteria.md](release-criteria.md)).

## 5. Status after Phase 03 (API level; scores unchanged until all levels have run)

| ID | API-level evidence (run 6, `evidence/phase03/`) | Still open |
|---|---|---|
| PR-01 | DT-01 R1-R4, W2-03/04, D01/D04/D05/D08: every unauthorised or misconfigured approval refused (400), unchanged | MC/DC unit tests; Playwright access checks |
| PR-02 | DT-02 R1-R8, W2-06 (5 variants, all 403), D06: no translator change to an approved unit succeeded | MCC/MC/DC on F18; Playwright UC-05 including a forced POST |
| PR-03 | DT-03 (18 cells), generated `state` (12 classes) and `target` classes: no invalid text/state combination stored | Unit tests including the OBS-01 branch |
| PR-04 | BVA 19/20/21 and 1199/1200/1201, DT-04 R1-R4: both limits behave as specified | Unit tests F12-F16; mutation CMO-1 |
| PR-05 | Response state always equals stored state (OBS-02 closed); new weaknesses OBS-10 (lenient inputs) and DC-01 (PUT unusable on translation units) | Triage of DC-01 and OBS-10; Playwright UI/API comparison |
| PR-06 | W1-05, W2-08: repeated saves and approvals add no change entry and no unit | - |
| PR-08 | FR-12 control and stale-editor tests at HTTP level: stale save refused, reviewer's state kept | Playwright two-context flow; unit tests F10, F11 |
| PJ-02, PJ-03 | Throttling (HTTP 429) appeared after about 5,000 admin requests in an hour (OBS-11). Mitigated by lighter restores and an admin-only limit override | CI needs the same override, or fewer setup requests |

## 6. Status after Phase 04 (unit level, white-box; scores unchanged until all levels have run)

| ID | Unit-level evidence (`evidence/phase04/`, docs/white-box-testing.md) | Still open |
|---|---|---|
| PR-01 | BR-02 MCC 4/4 and MC/DC pairs on F17; F20 6 combinations; CMO-2 mutants in F17/F19 killed | Playwright access checks |
| PR-02 | BR-03 MCC 8/8 and MC/DC pairs C1/C2/C3 on F18; all F18 mutants killed (S20 after an added test) | Playwright UC-05 including a forced POST |
| PR-03 | F02/F03/F22/F25 at 100% branch coverage, including the OBS-01 branch; OBS-12 found (misleading message, still refused); DC-02 found (read-only state handling) | Triage of DC-02 and OBS-12 |
| PR-04 | F12-F16, F21 at 100% branch coverage, BVA at N and H; CMO-1 mutants (H→N, H→N+100) killed; all killable `validators.py` survivors killed | Playwright UC-06 |
| PR-08 | F10, F11 and the F08 stale checks at 100% branch coverage | Playwright two-context flow |
| PJ-01 | **Mitigated:** all 22 functions at 100% statement and branch coverage, without exclusions or pragmas | - |
| PJ-02 | Weblate (1.2-1.9 GB), SonarQube (2.6 GB) and up to 10 mutation workers ran on the laptop. Under that load the Phase 03 API run timed out (run 2); it passed on an idle machine. SonarQube was stopped when not needed. | Run heavy tools one at a time, as planned |
| PJ-03 | Measured: about 1 mutant per minute sequentially (a full run of 275 would take about 4.5 hours); on 10 local workers, 113 mutants took about 10 minutes. Too long for every PR on hosted CI | CI design: mutation of changed business-rule functions only, or a scheduled full run |

## 7. Status after Phase 05 (browser level; scores unchanged until all levels have run)

| ID | Browser-level evidence (`evidence/phase05/`, docs/browser-testing.md) | Still open |
|---|---|---|
| PR-01 | UC-03 main/A1/A2/E1: approval only with review on and the review role; E1 shows no Approved choice | - |
| PR-02 | UC-05 main (save disabled), E1 (forced submission refused by the server), A1/A2 | - |
| PR-04 | UC-01 E1, UC-04 E2, UC-06 E1 (over H refused); UC-02 E1, UC-03 E2, UC-06 main/A1 (N boundary in the browser) | - |
| PR-05 | Every flow reads the string back through the API after the browser action: UI and stored state agree in 30/30 flows | - |
| PR-08 | UC-02 E2, UC-04 E1: stale saves refused in the browser with "The translation of the string has changed meanwhile" (text-conflict check); the review-state message of FR-12 is verified at unit level only, a state-only browser flow is open | - |
| PR-12 | Accessibility audited (axe-core, Lighthouse) on 6 screens; editor fixed (link-name 6→0, 88→91); remaining findings listed (browser-testing.md §6.4) | Remaining findings are recommendations; no fix required by the plan |
| PJ-02 | Browser runs on the laptop desktop need the laptop to be left alone (keystrokes once reached a test; that screenshot was discarded) | Announce desktop runs |

## 8. Status after Phase 06 (security, performance, recovery; all planned test levels have now run)

Residual scores are proposed here for the risks Phase 06 addressed (likelihood × impact, same scales as §1); the
final risk update of all risks is part of the completion report (Phase 08).

| ID | Phase 06 evidence (`evidence/phase06/`) | Residual (proposed) | Still open |
|---|---|---|---|
| PR-08 | PW-FR12-01: state-only change by the reviewer in a second browser window; the translator's stale save refused with FR-12's own message, reviewer's state kept, no change entry; PW-FR12-02 reload and save works | 1 × 4 = **4** (was 12) | - |
| PR-10 | k6: p95 73.4 / 76.4 ms (1 user), 138.5 / 112.9 ms (5 users), 0% failures; RC-03 met with a margin of ≥ 6.5× | 1 × 3 = **3** (was 6) | Not measured beyond 5 users or on server hardware |
| PR-11 | NF-REC-01/02: database and cache stopped during a save; old value kept, retry succeeds, exactly one change, PO file agrees | 1 × 4 = **4** (was 8) | OBS-21: a cache outage makes a save hang instead of failing fast |
| PR-13 | 30/30 access decisions; SC-01…07 passed; ZAP baseline and passive proxy scan, no High alert; pip-audit 1 finding (msgpack, not reachable) with a documented decision | 1 × 4 = **4** (was 8) | OBS-17…20 (hardening items; HTTPS settings only reviewable on this HTTP-only stack) |
| PR-01, PR-02 | PW-SEC-01 (forced approval stored as 20), PW-SEC-02 (forced change of an approved string refused), PW-SEC-03 | unchanged until Phase 08 | - |
| PJ-02 | k6, ZAP (3.75 GB image) and the desktop browser runs were run one at a time on an otherwise idle stack; the stopped-WSL restart left stale Docker sockets that had to be moved aside before Docker Desktop started (environment note in progress-log.md) | - | - |

## 9. Status after Phase 07 (CI gates, defect triage)

The confirmed defects are linked to the risks they realise (ci-defects-quality-gates.md §9). Residual scores are
still proposals; the final update is part of the completion report (Phase 08).

| ID | Phase 07 evidence (`evidence/phase07/`) | Residual (proposed) | Still open |
|---|---|---|---|
| PR-03 | DC-02 confirmed (S2, issue #2): a wrong state is stored after a read-only fill and flag removal (outside the W1/W2 flows, inside F09/F22); fixed by patch 0001 in PR #10, CI green. OBS-09 (schema allows states the view refuses) and OBS-12 (misleading message) confirmed as S4/S3 | 2 × 4 = **8** (was 8) until PR #10 is merged; then 1 × 4 = 4 | Merge PR #10 (review) |
| PR-05 | DC-01 (PUT unusable, S3) and OBS-08 (schema omits `q`, S4) confirmed; response and stored state agree in every test | unchanged | Upstream reports |
| PR-11 | OBS-21 confirmed (S3, issue #4) with a second reproduction: HTTP 500 after 198.7 s; root cause measured (38.5 s per cache access: 10 retries × 3-4 s DNS failure); no data loss, retry works | 1 × 4 = **4** (unchanged) | Configuration fix proposed (timeouts, bounded retry), not applied to the pinned stack |
| PR-02, PR-12 | OBS-06 (editable text box on an approved string, S4) and OBS-15 (typed text lost after session expiry, S3) confirmed as usability defects; the server refuses every forbidden change | unchanged | Upstream reports |
| PJ-03 | All 275 mutants run on every PR as 12 parallel shards (about 7-10 min); a full run took 11-14 min and 106-120 job-minutes on public-repository runners. The repository is private again: about 17 full runs fit in the 2,000 included minutes a month, and branch protection is not enforced on GitHub Free | 2 × 3 = **6** (was 9) | Count CI runs; GitHub Pro (Student Developer Pack) would restore enforcement |
| PJ-05 | Actual hours are still not recorded (effort log empty) | unchanged | Students record their own hours |
