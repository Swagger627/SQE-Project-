# Progress log, GQM metrics and defect policy

## 1. GQM definitions

**Goal.** Judge whether W1 and W2 can be released (completion report), and keep the testing on plan.

| ID | Question | Metric and exact formula | Data source |
|---|---|---|---|
| GQM-01 | How much of the required behaviour is verified? | Requirements coverage = FRs **FULLY VERIFIED** ÷ 12 × 100% | `traceability.md` status column; test reports |
| GQM-02 | How defect-prone is the tested scope? | Defect density = confirmed defects in scope ÷ KLOC of the in-scope functions. The KLOC denominator is fixed in Phase 03 from the inventory line ranges (`scripts/source_inventory.py`). | GitHub Issues with the label `confirmed`; test-basis §5 |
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
    Reviewed and approved by Student 2; committed locally under his identity (not pushed). Review run 7 repeated
    the result.
- **Hours:** NOT RECORDED for Phases 01-03. The effort log in `estimation.md` has no logged sessions yet.
- **Defects:** 1 reproduced defect candidate, **DC-01** (PUT cannot update a translation unit). Its GitHub Issue
  awaits team triage. Observations OBS-01 and OBS-03 to OBS-11 await triage; OBS-02 is closed (not a weakness).
- **GQM-01:** 0 / 12 FULLY VERIFIED (0%); 12 / 12 PARTIALLY TESTED (API level passed). **GQM-02:** not measurable
  yet (KLOC denominator fixed with the white-box phase; DC-01 not yet confirmed by triage).
  **GQM-03:** undefined (nothing closed).
- **Risks changed:** first assessment (risk-register.md).
- **Blockers:** the topic-change registration is still to be confirmed with the instructor (PJ-04).
- **Control actions:** start the white-box test image first (PJ-01); Student 2 supports the API-level unit tests;
  record hours per session (PJ-05).
- **Next:** Student 2 reviews Phase 03; triage DC-01; Phase 04 (white-box tests in the test image).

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

**Open decision for Phase 05:** the assignment's "documented fix through a pull request (fails before, passes
after)" may fix a confirmed Weblate defect. If so, the fix is kept as a reviewed patch file applied to a test copy
or test image, so the pinned baseline still verifies. Otherwise the fix is to our own code or configuration.
The team decides once a defect is confirmed.
