# Progress log and GQM monitoring

Weekly monitoring against the [test plan](test-plan.md) (assignment §2). Fill in one report per week
from the sources listed. Never back-fill measurements that were not taken; write NOT RECORDED.

## 1. GQM definitions

| ID | Goal | Question | Metric and formula | Data source | Frequency | Interpretation |
|---|---|---|---|---|---|---|
| GQM-01 | Show that every requirement of W1/W2 is verified | How many requirements are fully verified? | **Requirements coverage (%)** = FRs with status FULLY VERIFIED (every planned mandatory test in their traceability row has passed) ÷ 12 × 100. PARTIALLY TESTED and NOT TESTED counts are reported alongside it, but do not count. | [traceability.md](traceability.md) Result column; test reports | Weekly | Target 100% (RC-01a). Many PARTIALLY TESTED FRs mean work in progress or failing tests at some level. |
| GQM-02 | Judge the quality of the in-scope code | How many confirmed defects are found relative to the size of the tested code? | **Defect density** = confirmed defects (GitHub Issues triaged *valid*, in W1/W2 scope) ÷ in-scope KLOC. Provisional size = 1.777 KLOC (the 1,777 lines of the 59-function inventory; recomputed after call-path validation). | GitHub Issues (label `defect`, triage `valid`); traceability §3 | Weekly | Compared week to week. A rising density after a test area starts shows where defects cluster (input to Pareto). Defect candidates DC-01 to DC-04 count only after triage confirms them. |
| GQM-03 | Check that fixes are effective | How often do closed defects need to be reopened? | **Reopen rate (%)** = issues reopened at least once ÷ issues closed × 100 (cumulative) | GitHub Issues timeline | Weekly | Target 0%. Any reopen triggers a control action (review the fix and its regression test). |

## 2. Weekly report template

Copy this block for each week.

```markdown
### Week N (YYYY-MM-DD to YYYY-MM-DD)
| Item | Value |
|---|---|
| Planned work | (from test plan §J) |
| Actual completed work | |
| Planned vs actual effort | planned E for areas worked: … h / actual from effort log: … h |
| Requirements coverage (GQM-01) | fully verified x/12 (…%); partially tested y/12; not tested z/12 |
| Defects opened / closed / reopened | a / b / c |
| Defect density (GQM-02) | … per KLOC (size …) |
| Reopen rate (GQM-03) | …% |
| Risks changed | (ID: old score → new score, reason) |
| Gates status (G-01 to G-09) | |
| Blockers | |
| Control actions | (what we change in response, owner, due date) |
| Next-week plan | |
```

## 3. Reports

### Week 1 (2026-11-16 to 2026-11-22), status at 2026-11-21

| Item | Value |
|---|---|
| Planned work | Topic selection, environment, baseline, test basis, test plan |
| Actual completed work | Topic selected (InvenTree 1.7.3 Build Orders). Local stack validated. Baseline imported and verified (commit `b78f7d2`). Test environment and 2 feasibility tests (commit `94aafdd`). Phase 05A docs (requirements, business rules, test basis, traceability) and Phase 05B docs (this plan set) written, audited in Phase 05C (coverage metric corrected, 02B observations labelled PRELIMINARY, schedule marked PROVISIONAL) and committed locally (not pushed). Phase 06A (Student 2 area, started early from week 2): API fixture and seed script (roles, users, SQE records; repeatable), safe fixture restore, documented full reset re-verified, 8 W1 API tests (run 1: 6 passed, 2 failed on a test-code error; runs 2 and 3: 8/8 passed), evidence in `evidence/phase06a/`. Phase 06B (Student 2): restore extended and self-checked for issued, completed and cancelled builds; 10 W2 API tests (happy path, 6 negative or alternative cases, 3 role tests); W1+W2 runs 17/17, 17/17, 18/18 passed; all 20 role decisions automated; evidence in `evidence/phase06b/`. Checkpoint 06B-C: archive accumulation investigated (no supported removal of COMPLETE builds), contained by a cap of 100 with an explicit stop; two more consecutive runs 18/18 with the fixture at baseline after each; 20 role decisions and the evidence claims audited (first audit run had a false positive in our own script, kept); committed as `fb07a23` (author Student 2). Phase 06C (Student 2, not committed): focused OpenAPI spec (11 operations, 35 inputs) from the live schema and source; standard-library EP/BVA generator (184 cases: 154 EP, 30 BVA in 10 three-point sets); generator checks 11/11; generated API tests run 1 52 passed + 2 failed (our float-conversion bug, kept) + 1 xfail, run 2 54 passed + 1 xfail; constraint-change demo (C1 precision, C2 minimum) with predicted = actual 2 failures against the unchanged app; new defect candidate DC-05. |
| Planned vs actual effort | NOT RECORDED (no effort log before 2026-11-21; see [estimation.md §2](estimation.md#2-work-already-completed-before-this-estimate)) |
| Requirements coverage (GQM-01) | **Fully verified 0/12 (0%)**. Partially tested 12/12 after Phase 06C (FR-04 and FR-05 through generated cases); 10/12 after 06B; 4/12 after 06A. Not tested 0/12. (At Phase 05C: partially tested 1/12, FR-03 only. The Phase 05B draft reported 1/12 by counting any passing test; corrected in Phase 05C.) |
| Defects opened / closed / reopened | 0 / 0 / 0 (no GitHub Issues yet; DC-01 to DC-04 are untriaged candidates) |
| Defect density (GQM-02) | Not applicable yet: 0 confirmed defects, and the size is provisional |
| Reopen rate (GQM-03) | Not applicable (0 closed issues) |
| Risks changed | Initial assessment (risk register v1.0). No re-scoring yet: the API-W1 and API-W2 results are consistent with the current PR-02, PR-03, PR-05 and PR-06 ratings. DC-03 closed as not a defect (behaves as documented). PR-01 (DC-01) unchanged: not exercised by design. New candidate DC-05 (06C) relates to PR-08 (allocation recorded against the wrong build); PR-08 not re-scored until triage. |
| Gates status | G-01 to G-09: PENDING (04B baseline: one function at 72%; one-line mutation sample 7/8) |
| Blockers | Submission deadline unknown |
| Control actions | S2 to lead test management and S3 to lead defect management (PJ-03); heavy tools run one at a time (PJ-01); confirm the submission date and repository registration with the instructor or LMS |
| Next-week plan | Test plan §J, week 2: call-path validation, W1 unit tests, deterministic race test (Student 1), consumable-line API test (DC-02), deterministic race test, OpenAPI spec and generator, use-case specs, SonarQube baseline scan |
