# Release (exit) criteria

Three measurable release criteria. RC-01 and RC-02 are tied to the highest product risks. The actual results
stay PENDING until the evidence exists. Release recommendation rule: **release** only if RC-01, RC-02 and
RC-03 all pass, and every open defect of severity S1/S2 has a triage decision. Otherwise **hold**, listing the
failed criteria.

| ID | Criterion | Related risks | Quantitative target | Measurement method | Actual result | Evidence source | Status |
|---|---|---|---|---|---|---|---|
| RC-01 | Authorisation is correct | PR-01, PR-02, PR-13 | **100%** of planned access decisions match the matrix (test-design §7: API checks plus ≥ 4 Playwright checks), including DT-01 R1-R4 and DT-02 R1-R8; **0** unauthorised approvals or changes to approved units | Count the passing access, DT-01 and DT-02 tests in the API and Playwright JUnit reports ÷ planned count | **30 / 30 = 100%**: API 20 (DT-01 R1-R4, DT-02 R1-R8, 4 no-rights checks, API-SEC-01…04) and browser 10 (PW-SEC-01…07, UC-05-E1, UC-05-E2, UC-06-E2) matched the matrix; 0 unauthorised approvals or changes to approved units (security-testing.md §2) | `evidence/phase03/12_junit_run6.xml`, `evidence/phase06/security/junit_controls.xml`, `evidence/phase06/browser/junit_desktop.xml` (47 passed) | **MET** (Phases 03, 05, 06) |
| RC-02 | Translation rules and states are correct | PR-04, PR-03, PR-08 | **100%** of BR-01 boundary cases (N and H, 3 points each), DT-03, DT-04 and state transitions T01-T14 / D01-D09 pass; **100%** of refused requests leave text and state unchanged on read-back | Generated and hand-written API tests plus Playwright UC-02/UC-04/UC-06 exception flows; read-back assertions | 100%: BR-01 3-point BVA for N (19/20/21) and H (1199/1200/1201), DT-03, DT-04, T01-T14 and D01-D09 all passed; every refused request left text and state unchanged on read-back; UC-02/04/06 exception flows passed | `evidence/phase03/12_junit_run6.xml` (178 passed + 2 xfailed, DC-01 outside this criterion), `evidence/phase05/11_junit_run5.xml` (38 passed) | **MET** (Phases 03 and 05; rerun in the final regression) |
| RC-03 | Saving a translation is fast enough | PR-10 | `PATCH /api/units/{id}/`: **p95 ≤ 500 ms** with 1 user and **p95 ≤ 1000 ms** with 5 users; **< 1%** unexpected failures; each setup run twice for ≥ 60 s at steady state | k6 output (p95 in ms, requests per second, failure %), same build, machine and starting data | 1 user: p95 **73.4 / 76.4 ms** (0.95 req/s); 5 users: p95 **138.5 / 112.9 ms** (4.65 / 4.68 req/s); 0% unexpected failures in 674 judged requests; 60 s steady state after a 10 s warm-up, each setup twice (performance-recovery.md §2) | `evidence/phase06/perf/` (k6 console, summary export, raw metrics) | **MET** (Phase 06) |

**Why these limits.** RC-03 covers interactive editing on one laptop: half a second keeps a single editor
responsive, and the 5-user limit allows for row locking (F10) while staying below what feels like a timeout.
The limits are set **before** testing and will not be relaxed after measurement. A miss is reported as a
failure.

## Mandatory assessment gates (from the assignment; not redefined here)

| Gate | Required by the assignment | Target | Status |
|---|---|---|---|
| G1 White-box coverage | 100% statement and branch coverage of the server-side business logic; uncovered code justified | 100% of the 22 in-scope functions (test-basis §5), with any remaining line justified individually | **MET** (Phase 04): 410/410 statements, 268/268 branches of the 22 functions; no line needed defending (white-box-testing.md §3) |
| G2 MCC and MC/DC | Complete MCC on the critical module, then MC/DC pairs | F18 (DT-02 R1-R8; MC/DC set R1, R2, R4, R6) plus BR-02 | **MET** (Phase 04): BR-03 8/8 MCC + pairs C1/C2/C3; BR-02 4/4 + pairs (white-box-testing.md §5) |
| G3 API coverage | EP and 3-point BVA on every input with generated data; rule refusals, invalid transitions, repeated requests, read-back | Every input in test-design §5 | **MET** (Phase 03): 21 inputs, 56 EP and 21 BVA generated cases, DT-01-04, T01-T14, D01-D09 all passed (evidence/phase03/08_api_coverage.md) |
| G4 Use cases | 2 per member, each with ≥ 2 alternative and ≥ 2 exception flows, all automated in Playwright | UC-01 to UC-06, every flow | **MET** (Phase 05): 6 use cases, 30/30 flows automated and passing with read-back postconditions (browser-testing.md §4) |
| G5 Mutation | Score reported; ≥ 2 custom operators; ≥ 15 surviving mutants analysed; killable ones killed | CMO-1, CMO-2; threshold justified from the first run | **MET** (Phase 04): 98.5% (271/275), 100% without the 4 equivalent mutants; CMO-1, CMO-2; 22 survivors analysed, 18 killed (white-box-testing.md §7). Threshold for CI: PENDING (G10) |
| G6 SonarQube | Metrics reported and explained; hand CFG compared | F15 CFG vs SonarQube | **MET** (Phase 04): metrics and findings reported; F15 V(G) 6 vs SonarQube 7 explained (white-box-testing.md §4, §6) |
| G7 Security | ≥ 4 Playwright access decisions; ZAP passive; ≥ 2 controls reviewed; dependency audit | test-design §7; NFR-03 | **MET** (Phase 06): 7 Playwright access decisions PW-SEC-01…07 (+ 4 API-SEC); ZAP baseline and passive proxy over the signed-in workflows, no High alert; 7 controls reviewed and checked (SC-01…07); pip-audit of 219 packages, 1 finding with a documented decision (security-testing.md) |
| G8 Usability and accessibility | 2 task tests (one with a refusal and correction), keyboard test, Lighthouse plus axe-core before and after one fix | UC-06, NFR-02 | **MET** (Phase 05): UT-01, UT-02 (refusal and correction), keyboard test, axe-core and Lighthouse before/after the editor fix: link-name 6→0, Lighthouse 88→91 (browser-testing.md §5-6) |
| G9 Performance and recovery | Limits set first; k6 1 and 5 users × 2 runs; one automated recovery test | RC-03, NFR-04 | **MET** (Phase 06): RC-03 met in all 4 runs; recovery tests NF-REC-01 (database) and NF-REC-02 (cache) passed (performance-recovery.md) |
| G10 CI | GitHub Actions on every PR: SonarQube, all tests, mutation; blocking thresholds; no escape hatches; one documented fix PR; one blocked PR | Thresholds justified from evidence | PENDING |
