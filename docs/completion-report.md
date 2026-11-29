# Test completion report and release decision (Phase 08)

Status on 2026-11-29, `main` after PR #10 and PR #11 (Weblate 2026.11.2, commit `3562388d`, Translation and Review
module, workflows W1 and W2). Every figure below is taken from a measured result in Chapters 1-9; nothing is
estimated unless it is labelled as an estimate.

## 1. Milestones

| Phase | Content | Owner | Date | Commit(s) on `main` | Result |
|---|---|---|---|---|---|
| 01 | Weblate selected (restart after a retired InvenTree attempt), pinned environment, fixture, W1/W2 verified in API and UI | Student 1 | 2026-11-28 | `51ccf26`, `d2bc58b` | COMPLETE |
| 02 | 12 FRs, 4 BRs, test basis, test plan, risk register, PERT, release criteria, traceability, test design | shared (committed by Student 1) | 2026-11-28 | `c3f9c89` | COMPLETE |
| 03 | API tests, focused OpenAPI spec, EP/BVA generator (77 cases), two-constraint regeneration, DC-01 | Student 2 | 2026-11-28 | `e56544a`, `54253bd` | COMPLETE |
| 04 | White-box tests (100%/100% of 22 functions), CFG, MCC/MC/DC, SonarQube, mutation (2 custom operators), DC-02 | Student 1 | 2026-11-28 | `5631700`, `cb1b2b8`, `00746a0` | COMPLETE |
| 05 | Six use cases, 30 Playwright flows, usability tasks, keyboard test, axe-core and Lighthouse before/after a fix | Student 3 | 2026-11-28 | `a72a6d2` | COMPLETE |
| 06 | Access matrix (30 decisions), 7 controls, ZAP passive scans, pip-audit, k6 (4 runs), recovery tests, FR-12 browser flow | Student 3 | 2026-11-28 | `56ece75` | COMPLETE |
| 07 | CI quality gates, blocked PR #1, documented fix PR #10 (DC-02), triage (8 confirmed defects), RCA, Pareto, GQM | Student 1 (coordinator), shared | 2026-11-29 | `4a94c62`, `0ff9f10`, `ecb7e96` (PR #10), `8e15216` (PR #11) | COMPLETE |
| 08 | Completion report, release decision, rubric audit, final PDF | shared (committed by Student 1) | 2026-11-29 | this report's PR | COMPLETE when merged |
| 01B audit | Audit of Phases 01-05 before the first push | Student 1 | 2026-11-28 | `52cbd4e` | COMPLETE |

The schedule in estimation.md planned five weeks (2026-11-23 to 2026-12-27); the work was done in a compressed
period. The schedule was marked provisional because the submission date was not recorded in the brief we hold.

## 2. Team contributions

| Student | GitHub | Owned areas (examined in the viva) | Use cases | Commits on `main` (excluding merges) |
|---|---|---|---|---|
| Faseeh (24I-3009) | Swagger627 | (1) static analysis, white-box testing, MCC/MC/DC, mutation, CI; test-management coordination | UC-01, UC-02 | 20 |
| Mughees Hiader (24I-3181) | MugheesHiader476 | (2) API testing and automated test-data generation | UC-03, UC-04 | 4 |
| Mazhar (24I-3077) | mazhar3077 | (3) use cases, usability, accessibility, security, performance, recovery | UC-05, UC-06 | 2 |
| Shared | - | test management (requirements, risks, estimation, traceability, defect management, this report) | - | committed by Student 1 |

Commit counts measure who committed, not effort: phases were committed as a whole by their owner after review
(environment.md §9), and the shared documents were committed by Student 1. Each phase's work was attributed to the
student who owns it (`scripts/switch-student.ps1`); merges of PR #10 and PR #11 were authorised by Student 1 with the
stated approval of Students 2 and 3.

## 3. Effort: estimate versus actual

| Measure | Value |
|---|---|
| PERT expected total (16 work items, E = (O + 4M + P) / 6) | **176.83 h** |
| Standard deviation of the total (√ΣSD²) | 8.37 h |
| About 95% of outcomes below (normal approximation, E + 2·SD) | ≈ 194 h |
| Actual hours recorded | **UNKNOWN**: the effort log in estimation.md has no entry for any phase |
| Variance (actual − estimate) | cannot be computed |

The comparison of estimated with actual effort, which the rubric asks for, **cannot be completed**: no student
recorded working time, and none was reconstructed afterwards. Commit timestamps show when work was committed, not how
long it took, and machine time (for example 106-120 job-minutes per CI run) is not human effort. Using either would
fabricate the actuals. This is recorded as an assessment limitation and as project risk PJ-05.

## 4. Release criteria: actual versus target

| ID | Criterion | Target | Actual | Status |
|---|---|---|---|---|
| RC-01 | Authorisation is correct | 100% of planned access decisions match the matrix; 0 unauthorised approvals or changes to approved units | **30 / 30 = 100%** (API 20, browser 10); 0 unauthorised approvals or changes | **MET** |
| RC-02 | Translation rules and states are correct | 100% of BR-01 3-point boundaries (N and H), DT-03, DT-04, T01-T14 and D01-D09 pass; 100% of refused requests leave text and state unchanged | **100%**: all boundary, decision-table and transition cases passed with read-back (API 178 passed + 2 strict xfail for DC-01, which is outside this criterion; Playwright exception flows passed) | **MET** |
| RC-03 | Saving is fast enough | p95 ≤ 500 ms (1 user), ≤ 1000 ms (5 users), < 1% unexpected failures, 2 runs each, ≥ 60 s steady state | p95 **73.4 / 76.4 ms** (1 user) and **138.5 / 112.9 ms** (5 users); **0%** failures in 674 judged requests | **MET** |

Assessment gates G1-G10 (release-criteria.md): all **MET**, G10 since Phase 07 (CI on every PR, required check,
blocked PR #1, documented fix PR #10).

## 5. Current state of quality (measured)

| Area | Result | Source |
|---|---|---|
| Requirements | 12/12 FULLY VERIFIED (GQM-01 = 100%) | traceability.md |
| Latest CI on `main` | every gate green: white-box 162 passed + 2 strict xfail (DC-02 on the pinned release), coverage 410/410 statements and 268/268 branches, 275 mutants with only the 4 equivalent survivors, SonarQube gate OK, API 178 passed + 2 strict xfail (DC-01), browser 47/47, security controls 11/11, patched application 162 + 685 passed | Chapter 8 |
| Security | 30/30 access decisions; 7 controls; ZAP: 0 High, CSP inline styles (Medium) accepted; pip-audit: 1 advisory (msgpack) not reachable | Chapter 6 |
| Performance | RC-03 met with a margin of at least 6.5× | Chapter 7 |
| Recovery | database and cache outage during a save: no partial or duplicate change, retry stores exactly one change (NFR-04) | Chapter 7 |
| Defects | 8 confirmed: 1 closed (DC-02, S2, fixed and verified); 7 open: 4 × S3 (DC-01, OBS-12, OBS-15, OBS-21), 3 × S4 (OBS-06, OBS-08, OBS-09); 0 S1; 0 reopened | Chapter 9 |
| Metrics | GQM-02 = 3 / 0.985 = 3.05 defects per KLOC of the in-scope functions; GQM-03 = 0 / 1 = 0% | Chapter 9 |

## 6. Residual risks

| Risk | Residual (L × I) | Remaining exposure | Mitigation in place |
|---|---|---|---|
| PR-01, PR-02 (unauthorised approval, translator edits approved text) | not re-scored (was 10 each); the planned evidence for "Low" is complete | none found (DT-01, DT-02, MCC, MC/DC, PW-SEC) | server-side checks; mutation-tested |
| PR-03 (invalid state stored) | 1 × 4 = 4 | DC-02 fixed only in the patched application; the pinned release still has it | patch 0001; avoid the Fill read-only add-on with a read-only flag on the unpatched release |
| PR-05 (API reports differ from behaviour) | 3 × 3 = 9 (unchanged) | DC-01, OBS-08, OBS-09 (contract and schema mismatches) | clients use PATCH; documented |
| PR-08 (stale editor overwrites a review) | 1 × 4 = 4 | none found (FR-12 in unit, API and browser tests) | text and review-state checks |
| PR-10 (slow saves) | 1 × 3 = 3 | not measured beyond 5 users or on server hardware | - |
| PR-11 (dependency failure during a save) | 1 × 4 = 4 | OBS-21: a cache outage stalls a save for 2-3 minutes before HTTP 500 (no data loss) | retry works; configuration fix proposed |
| PR-12 (editor messages and accessibility) | 3 × 3 = 9 (unchanged) | OBS-15 (typed text lost after session expiry), remaining axe/Lighthouse recommendations | one screen fixed and verified |
| PR-13 (weak security control) | 1 × 4 = 4 | OBS-17-20 hardening items; HTTPS settings could not be checked on the HTTP-only test stack | controls verified; decisions documented |
| PJ-05 (effort and attribution) | 3 × 3 = 9 (unchanged) | actual hours UNKNOWN | attribution per phase owner |

## 7. Release decision

**Rule** (release-criteria.md): release only if RC-01, RC-02 and RC-03 all pass and every open S1/S2 defect has a
triage decision; otherwise hold.

**Evaluation.** RC-01, RC-02 and RC-03 are met. There is no S1 defect; the only S2 defect (DC-02) is fixed, verified
and closed, so no open S1/S2 defect remains. All open defects are S3 or S4, each with a triage decision and a
workaround. All assessment gates G1-G10 are met.

**Decision: RELEASE, with conditions,** for the tested scope: the Translation and Review workflows W1 and W2 of
Weblate 2026.11.2 as the patched application (pinned release plus `patches/weblate/0001`), in the tested
configuration. Conditions:

1. Deploy with patch 0001, or do not combine the Fill read-only strings add-on with read-only flags on the unpatched
   release (DC-02).
2. Configure short connect timeouts and a bounded retry for the cache client, or monitor Valkey so an outage is
   noticed quickly (OBS-21).
3. Enable HTTPS in any real deployment (`ENABLE_HTTPS`, secure cookies, HSTS): the test stack is HTTP-only on
   127.0.0.1, so those settings were reviewed but not verified (Chapter 6).
4. Use `PATCH` instead of `PUT` for unit updates (DC-01) and keep the schema mismatches (OBS-08, OBS-09) in client
   documentation until upstream corrects them.
5. Report DC-01, DC-02 and OBS-21 upstream with the regression tests.

A **hold** would be the right decision for the unpatched release in an installation that uses the Fill read-only
strings add-on, because DC-02 would then be an open S2 defect there.

## 8. Limitations

- Actual effort is UNKNOWN (section 3).
- The test environment is one laptop and HTTP-only; performance was measured up to 5 users.
- Defects other than DC-02 are upstream defects and were reported in this project's tracker only.
- Only one major (S2) defect exists, so the second root-cause analysis is on an S3 defect.
- The repository was public without proper authorisation for about 1 h 46 min during Phase 07 before the team
  approved a public repository (Chapter 8).
- The brief asks for a ZIP of the repository with the PDF; the team decided to submit this PDF only, with the public
  repository as supporting evidence. The section letter required by the file-name rule and the instructor's name were
  not available in the project records.

## 9. Lessons learned

1. **Pin everything and verify it automatically.** The manifest check of 2,693 pinned files and digest-pinned images
   made every result reproducible and let CI reuse the laptop's images unchanged.
2. **Coverage is not test strength.** 100% statement and branch coverage still let 22 mutants survive in Phase 04;
   the blocked PR #1 shows the same in CI: a weakened boundary value passed every test and the coverage gate.
3. **Read the gate, not the badge.** SonarQube's default gate said OK on a first analysis without evaluating
   anything; an overall-code gate showed the real state (ERROR until the reviewed false positive was resolved).
4. **Test the recovery of every dependency.** The database outage failed fast; the cache outage revealed library
   defaults that stall a request for minutes (OBS-21).
5. **Infrastructure failures are not test results.** Several runs failed on timeouts, rate limits or a missing mount
   point; each was diagnosed, fixed and kept as evidence instead of being retried until green.
6. **Record effort while working.** Without a time log the estimate-versus-actual comparison is impossible
   afterwards.
7. **A standing team decision outranks an ambiguous answer.** Changing the repository's visibility without clear
   approval had to be reversed; repository settings need explicit owner approval.

## 10. Conclusion

The W1/W2 module meets all three release criteria with measured evidence at every test level, and the CI pipeline
enforces the same evidence on every change. The one major defect found (DC-02) was fixed through a documented pull
request; the remaining seven confirmed defects are minor upstream issues with workarounds. The recommendation is to
release the tested scope with the conditions in section 7.
