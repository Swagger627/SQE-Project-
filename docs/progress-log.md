# Progress log, GQM metrics and defect policy

## 1. GQM definitions

**Goal.** Judge whether W1 and W2 can be released (completion report), and keep the testing on plan.

| ID | Question | Metric and exact formula | Data source |
|---|---|---|---|
| GQM-01 | How much of the required behaviour is verified? | Requirements coverage = FRs **FULLY VERIFIED** ÷ 12 × 100% | `traceability.md` status column; test reports |
| GQM-02 | How defect-prone is the tested scope? | Defect density = confirmed defects in scope ÷ KLOC of the in-scope functions. The KLOC denominator was fixed in Phase 04 from the inventory line ranges (`scripts/source_inventory.py`). | GitHub Issues with the label `confirmed`; test-basis §5 |
| GQM-03 | Are fixes holding? | Reopen rate = defects reopened at least once ÷ defects closed × 100% (undefined while none are closed) | GitHub Issues history |

**Requirement statuses:**
- **NOT TESTED:** no planned test has run.
- **PARTIALLY TESTED:** at least one planned test has run, but not all mandatory planned tests for that FR
  have passed.
- **FULLY VERIFIED:** every mandatory planned test listed for the FR in `traceability.md` has passed, with
  evidence.

Phase 01B probes do not change a status.

## 2. Weekly report template

```
### Week N (dates)
- Planned work (from estimation.md schedule):
- Completed work (with evidence links):
- Hours: estimated vs actual per E-ID:
- Defects: new / closed / reopened (IDs):
- GQM-01 requirements coverage: x / 12 (y%) | GQM-02 defect density: | GQM-03 reopen rate:
- Risks changed (ID, old → new score, reason):
- Blockers:
- Control actions (what we change because of the numbers above):
- Next week:
```

## 3. Reports

### Week 1 (2026-11-23 to 2026-11-29), status at 2026-11-28

- **Planned:** restart on Weblate; environment; test management documents.
- **Completed:**
  - InvenTree retired (commit `51ccf26`);
  - pinned Weblate environment, fixture and W1/W2 verification through the API and UI (commit `d2bc58b`,
    `evidence/phase01b/`);
  - synthetic test passwords rotated (see environment.md §6);
  - Phase 02 documents drafted and audited. The audit enlarged the white-box scope from 17 to 22 functions
    (F19, F22 and three helpers hold W1/W2 rules); PJ-01 raised to 16; E02 raised to 33 hours.
  - Phase 03 (API testing and test-data generation, owner Student 2): pinned test image, `test-api` command,
    `sqe_outsider`, 4 API test modules, focused OpenAPI spec, generator (77 cases), two-constraint demonstration,
    coverage inventory. Final run: **178 passed, 2 xfailed (DC-01), 0 failed** (`evidence/phase03/`).
    Reviewed and approved by Student 2; committed and pushed under his identity (`e56544a`). Review run 7 repeated
    the result.
  - Phase 04 (white-box, SonarQube, CFG, MCC/MC/DC, mutation; owner Student 1): white-box test environment
    (`./scripts/whitebox.ps1`), 161 white-box tests passed + 1 strict xfail (DC-02); **100% statement (410/410)
    and branch (268/268) coverage of the 22 in-scope functions**; CFG of F15 (V(G) 6, SonarQube 7, explained);
    BR-03 MCC 8/8 and MC/DC pairs, BR-02 MCC 4/4; SonarQube gate OK (no new-code condition on a first analysis),
    0 bugs, 1 vulnerability and 1 smell, both false positives; mutation score 98.5% (271/275), 100% without the 4
    equivalent mutants; 22 survivors analysed, 18 killed by added tests (`evidence/phase04/`,
    docs/white-box-testing.md). Reviewed by Student 1; final audit corrected the S14 classification; committed
    and pushed (`5631700`).
  - Phase 05 (use cases, Playwright, usability, accessibility; owner Student 3): full use-case specifications;
    Playwright 1.65.1 suite with real full-screen laptop screenshots; **30/30 use-case flows passing** (38 tests with
    accessibility and usability), each with read-back postconditions; 2 usability tasks and a keyboard test;
    axe-core and Lighthouse before/after one fix of the editor (link-name 6→0, Lighthouse accessibility 88→91);
    OBS-14 to OBS-16 (docs/browser-testing.md).
  - Phase 06 (security, performance, recovery; owner Student 3): **30/30 role-access decisions** match the matrix
    (API 20, browser 10; RC-01 MET); 7 security controls reviewed in source and configuration and checked over HTTP
    (SC-01…07); OWASP ZAP 2.17.0 baseline (0 FAIL) and a passive proxy scan over the signed-in workflows (47/47
    tests through ZAP, 1,747 requests), no High alert; pip-audit of 219 packages, 1 finding (msgpack, not
    reachable) with a documented decision; **k6: p95 73.4 / 76.4 ms (1 user) and 138.5 / 112.9 ms (5 users), 0%
    failures (RC-03 MET)**; recovery tests for a database and a cache outage during a save passed (NFR-04); FR-12
    verified in the browser with a state-only change from a second window. OBS-17 to OBS-21 recorded
    (docs/security-testing.md, docs/performance-recovery.md, `evidence/phase06/`).
  - Report evidence (2026-11-28): real full-screen screenshots of Phases 03 and 04, taken from live re-runs (API suite
    178 passed + 2 xfailed; white-box 161 passed + 1 xfailed, 100% / 100%; MC/DC 14 passed; generator and
    constraint demo reproduced; SonarQube re-analysis 2 open issues) and embedded as captioned figures
    (test-design.md §5.1, white-box-testing.md); Phase 05 screenshots retaken square (desktop run 5, 38/38). Two
    harness fixes came out of it: a longer timeout for the fixture's repository commit, and SonarQube excluding
    `node_modules`.
  - Phase 07 (CI quality gates and defect management; shared, coordinated by Student 1, 2026-11-29): GitHub Actions
    pipeline on every PR to `main` (integrity, white-box + 100%/100% coverage gate of the 22 functions, all 275
    mutants on 12 shards with only the 4 reviewed equivalent survivors allowed, SonarQube with a gate on overall
    code, API/browser/security tests against the stack, final "All quality gates" check, deploy only after it);
    repository made public (later reverted because the team had not approved it, then made public again on the
    owner's explicit approval after a second history scan and redactions), branch protection on `main` enforced and tested; PR #1 (weakened boundary
    test) **blocked** by the mutation gate; PR #10 fixes **DC-02** with a one-line patch to a copy of Weblate
    (regression tests failed before, passed after; 685 Weblate tests pass on the patched application), merged as
    `ecb7e96` with `main` green and issue #2 closed; triage of 23 items, 8 confirmed defects (issues #2-#9), RCA of DC-02 and OBS-21, Pareto
    (docs/ci-defects-quality-gates.md, `evidence/phase07/`).
  - Phase 08 (completion report and final PDF; shared, committed by Student 1, 2026-11-29): completion report with
    the release decision (RELEASE with conditions; RC-01-RC-03 met, no open S1/S2 defect), rubric audit, findings
    register with root cause and fix for every finding, final PDF built reproducibly from the documents
    (`report/`), with every generated case, executed test, mutant and function in its appendices
    (docs/completion-report.md, docs/rubric-audit.md).
- **Hours:** NOT RECORDED for Phases 01-08 (UNKNOWN; not reconstructed; the estimate-versus-actual comparison
  cannot be made, completion-report.md §3). The effort log in `estimation.md` has no logged sessions yet.
- **Defects (Phase 07 triage):** new confirmed 8 (DC-02 S2 #2; DC-01 S3 #3; OBS-21 S3 #4; OBS-12 S3 #5; OBS-09 S4 #6;
  OBS-08 S4 #7; OBS-15 S3 #8; OBS-06 S4 #9); closed 1 (DC-02, fixed and verified on `main`); reopened 0. The
  other 15 items are observations, environmental limitations or not defects.
- **GQM-01:** **12 / 12 FULLY VERIFIED (100%)** after Phase 06 (was 0 / 12 until all levels had run). **GQM-02:** denominator fixed in Phase 04:
  the 22 in-scope functions span 985 lines (0.985 KLOC, `scripts/source_inventory.py`). Measured 2026-11-29: 3
  confirmed defects lie in the in-scope functions (DC-01 in F02, DC-02 in F09/F22, OBS-12 in F02), so **3.05 per
  KLOC** (all 8 confirmed defects: 8.12 per KLOC; 5 lie outside the functions).
  **GQM-03:** 0 reopened ÷ 1 closed = **0%** (DC-02).
- **Risks changed:** first assessment (risk-register.md); after Phase 06 proposed residual scores PR-08 12 → 4,
  PR-10 6 → 3, PR-11 8 → 4, PR-13 8 → 4 (risk-register.md §8); after Phase 07 PJ-03 9 → 3 (mutation fits every PR, free
  minutes) and PR-03 8 → 4 (DC-02 fixed and verified) (risk-register.md §9).
- **Blockers:** the topic-change registration is still to be confirmed with the instructor (PJ-04).
- **Control actions:** start the white-box test image first (PJ-01); Student 2 supports the API-level unit tests;
  record hours per session (PJ-05).
- **Environment note (Phase 06):** after the WSL shutdown Docker Desktop crashed on start with "The file cannot be
  accessed by the system" on stale AF_UNIX socket files; moving `%LOCALAPPDATA%\Docker\run` and
  `%LOCALAPPDATA%\docker-secrets-engine` aside (renamed, not deleted) fixed it.
- **Next:** keep PR #1 open and blocked; completion report with the release/hold decision and the final PDF
  (Phase 08); actual hours remain UNKNOWN unless the students supply their own records.

## 4. Defect triage policy

| Item | Rule |
|---|---|
| When to log | Only after reproduction **twice** with saved evidence (request, response, read-back or screenshot) on the pinned version. Observations stay in test-basis §4 until then. Then open a GitHub Issue. |
| Severity | **S1** data loss, or an authorisation bypass (e.g. PR-01/PR-02 confirmed); **S2** a wrong rule outcome or state with no workaround; **S3** a wrong outcome with a workaround, or a misleading response (e.g. OBS-02 if confirmed); **S4** cosmetic, documentation or schema mismatch (e.g. OBS-08, OBS-09) |
| Priority | **P1** fix or decide before release; **P2** before the completion report; **P3** record only. Priority follows the risk score of the linked PR-xx. |
| Status | New → Triaged (decision: fix / won't fix (upstream) / duplicate / not a defect) → In progress → Fixed → Verified → Closed; Reopened if the regression check fails |
| Root cause | 5 Whys plus a fishbone (people, process, code, configuration, environment, data) for **at least 2 major (S1/S2) defects**, each with corrective and preventive actions |
| Fix verification | Rerun the failing test, plus the regression set for the same BR (unit, API, Playwright) |
| Closure | The fix is verified, the regression is green, evidence is linked, the issue is updated |
| Pareto | At the end: confirmed defects by category (rule, permission, API contract, UI or accessibility, security, performance), sorted, with a cumulative %. Only from issues actually logged. |

Upstream code is not changed in place (`upstream/weblate` stays pinned and verifiable).

**Open decision for the CI phase (07):** the assignment's "documented fix through a pull request (fails before, passes
after)" may fix a confirmed Weblate defect. If so, the fix is kept as a reviewed patch file applied to a test copy
or test image, so the pinned baseline still verifies. Otherwise the fix is to our own code or configuration.
The team decides once a defect is confirmed.
