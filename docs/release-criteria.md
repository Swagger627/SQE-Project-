# Release criteria and assessment gates

Version 1.0, 2026-11-21. These are the test plan's measurable exit criteria
([test-plan.md §L](test-plan.md#l-exit-criteria)). The final report shows actual against target and a
**release or hold** decision. Actual results stay **PENDING** until measured.

## 1. Primary release criteria

| ID | Quality attribute | Related risks | Quantitative target | Measurement method | Evidence source | Actual | Status |
|---|---|---|---|---|---|---|---|
| **RC-01** | Functional correctness of the W1/W2 business rules | **PR-03**, **PR-02** (two of the three highest product risks) | (a) Requirements coverage (GQM-01) = 12/12 FRs FULLY VERIFIED (every planned mandatory test in the traceability row has passed). (b) 100% of test cases traced to BR-01, BR-02 and BR-04 pass. (c) 0 open Critical or High severity defects in FR-01 to FR-12 that triage has not accepted. | Count from the traceability matrix; JUnit/pytest results; GitHub Issues filtered by severity and status | `docs/traceability.md`, test reports in `evidence/`, GitHub Issues | PENDING | PENDING |
| **RC-02** | Data consistency and authorisation of the shared records | **PR-01** (highest product risk), PR-05, PR-06 | (a) The stock-consistency invariant (COMPLETE ⇒ allocated stock consumed exactly once; CANCELLED without `remove_allocated_stock` ⇒ not consumed) holds in 100% of executed ordering scenarios: finish→cancel, cancel→finish, finish→hold, each in both task orders. (b) Repeated-request tests show 0 duplicate `BuildItem` records and 0 double consumption. (c) Access matrix: 10 of 10 role decisions match expected; 0 unauthorised successes. | Deterministic integration tests with stock read-back; API repeat tests; role-based API and Playwright checks | Test reports; access-matrix table | PENDING | PENDING |
| **RC-03** | Performance and recovery of a state-changing operation | PR-07, PR-10 | (a) `POST /api/build/{id}/allocate/` with a dedicated synthetic stock item: p95 ≤ 500 ms with 1 virtual user and ≤ 1000 ms with 5, unexpected failures < 1%, each load run twice with ≥ 60 s at steady state. (b) Recovery test: after the injected failure, 0 partial writes; after restore and retry, the expected final state with 0 duplicate records, in 3 of 3 consecutive runs. | k6 OSS summaries (p95, requests per second, failure %); recovery test assertions | k6 raw output; recovery test report | PENDING | PENDING |

**Justification of thresholds:**
- **RC-01 and RC-02:** they protect the three highest-scoring product risks (PR-01 = 20,
  PR-03 = 15, PR-02 = 12). These guard irreversible stock changes, so partial pass rates are not
  acceptable.
- **RC-03 (a):** allocation is an interactive form submission. 500 ms for one user matches the
  assignment's example. 1000 ms for five concurrent users allows for the row locks
  (`models.py` L1565, L1632) on a single shared laptop. Under 1% unexpected failures follows the
  assignment's example.
- **RC-03 (b):** the assignment requires the persisted state to be verified after failure and retry,
  without duplicates. Three runs show the result is repeatable.

**Decision rule.** All three criteria met → **RELEASE**. Any criterion not met → **HOLD**, unless the
failing item is explicitly accepted, with residual risk documented in the completion report. The
defect candidate DC-01 maps directly to RC-02(a), so the decision depends on its verification and on
any documented fix.

## 2. Mandatory assessment gates (assignment obligations, separate from the release criteria)

| Gate | Obligation (assignment PDF) | Target | Status |
|---|---|---|---|
| G-01 | Unit statement and branch coverage of server-side business logic | 100% statement and branch coverage of every function in the **validated** inventory ([traceability.md §3](traceability.md#3-server-side-function-inventory-pending-coverage-validation)); any uncovered line justified individually | PENDING (04B: one function at 72%) |
| G-02 | MCC and MC/DC on the critical module | Complete MCC tables, and MC/DC pairs derived from them, for CD-01 (BR-02), plus CD-03 and CD-04 in the same serializer; all four business rules covered by unit tests | PENDING |
| G-03 | Mutation testing | Cosmic Ray on the business-rule module (line-filtered to the validated inventory); ≥ 2 custom operators based on BR-01/BR-02; ≥ 15 surviving mutants analysed (equivalent, missing test, weak assertion); killable ones killed. CI threshold justified from the first full run (provisional ≥ 80%; the 04B one-line sample was 87.5%) | PENDING |
| G-04 | SonarQube | Metrics reported and analysed. Quality-gate thresholds (bugs, vulnerabilities, coverage on new code, duplication) set and justified from the baseline scan | PENDING |
| G-05 | CI quality gate | GitHub Actions on every PR runs SonarQube, all tests and mutation; merge is blocked on any failure or threshold breach; no `continue-on-error` or `\|\| true`; one documented fix PR (fails before, passes after); one PR blocked by the pipeline | PENDING |
| G-06 | API and integration | EP and 3-point BVA on every input using generator output; all API coverage criteria; rule rejections, invalid transitions, repeated requests; shared records read back after success and rejection | PENDING |
| G-07 | Use cases and browser | 2 use cases per member (6), each with ≥ 2 alternative and ≥ 2 exception flows, all automated in Playwright with postcondition checks | PENDING |
| G-08 | Usability, accessibility, security, performance | 2 task tests (one rejection and correction), a keyboard test, Lighthouse and axe before and after one fixed screen; ≥ 4 access decisions, ZAP passive scan, dependency audit; k6 runs as in RC-03(a) | PENDING |
| G-09 | Test management | Weekly GQM reports; ≥ 2 RCAs (5 Whys and fishbone) with corrective and preventive actions; Pareto by category; completion report with residual risk per risk | PENDING |

Gates G-01 to G-09 are marked obligations. They are tracked in the progress log but are not the
three release criteria.
