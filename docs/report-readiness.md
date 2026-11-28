# Report readiness (status on 2026-11-28, after the audit of Phases 01-05)

Maps every rubric component (test-plan.md §Q, 120 marks) to the result the report must show, where it is in our
documents, and the original evidence. **The final PDF does not exist yet**; it will be assembled from these
documents in Phase 08. Status: COMPLETE (result, table, figures and evidence in place), PARTIAL, PENDING.

## 1. Rubric matrix

| Rubric item (marks) | Required result or artifact | Document / table / figure | Original evidence | Status | Remaining work |
|---|---|---|---|---|---|
| System and scope (5) | Pinned system, W1/W2, roles, FRs, BRs, test basis, working fixture | workflows.md (role matrix, UI table, Figures 1.1-1.11); environment.md (Figures 2.1, 2.2, 4.1); requirements.md; business-rules.md; test-basis.md | `evidence/phase01b/` (probes, UI screenshots, `screenshots/`); `upstream/BASELINE.md` | COMPLETE | - |
| Static analysis and metrics (5) | SonarQube metrics and findings; hand CFG of F15 compared with SonarQube | white-box-testing.md §4 (Figure 4.1, V(G) 6 vs 7 explained), §6 (Figures 6.1-6.4, issue table) | `evidence/phase04/04_sonar_*`, `sonar_evidence/`, `screenshots/p04-06…09` | COMPLETE | Gate on overall code in CI (Phase 07) |
| Test plan, estimation and traceability (7) | Test plan; PERT estimates compared with actual effort; RTM | test-plan.md; estimation.md (16 PERT rows, totals); traceability.md | `docs/` | PARTIAL | **Actual hours are not recorded** (effort log empty): record them, then compare with the estimate; final RTM update after Phase 06 |
| Risk register and exit criteria (5) | 5×5 matrix, prioritised risks, entry/exit/suspension/resumption, measurable release criteria | risk-register.md §1-4; test-plan.md §I-L; release-criteria.md (RC-01..03, G1-G10) | `docs/` | PARTIAL | RC-01 and RC-03, gates G7, G9, G10 wait for Phases 06-07; final risk update |
| White-box unit testing (16) | 100% statement and branch coverage of the 22 functions; MCC and MC/DC | white-box-testing.md §3 (tables, Figures 3.1, 3.2), §5 (MCC/MC/DC tables, Figure 5.1) | `evidence/phase04/09_*` (161 passed + 1 xfailed, 410/410, 268/268), `03_mcdc_rows.jsonl` | COMPLETE | - |
| API and integration testing (10) | EP/BVA, decision tables, transitions, repeated requests, read-back, weaknesses | test-design.md §1, §3 (Figure 3.1), §5, §5.1 (Figures 5.1-5.5); traceability.md | `evidence/phase03/12_junit_run6.xml`, `08_api_coverage.md`, `screenshots/` (178 passed + 2 xfailed) | COMPLETE | - |
| Automated test-data generation (7) | Spec-driven generator; regeneration after two constraint changes | test-design.md §5, Figures 5.2-5.3 | `tests/team/api/openapi/`, `evidence/phase03/06_*`, `07_*`, `14_*`, `generated_input_inventory.md` | COMPLETE | - |
| Use case specification (3) | 6 use cases, 2 per member, ≥ 2 alternative and ≥ 2 exception flows each | use-cases.md (UC-01..06, owners) | - | COMPLETE | Each owner rehearses their two use cases for the viva |
| Use case test automation (6) | Every flow automated with postcondition checks | browser-testing.md §4 (30-row result table, Figures 5.1-5.6, FR-12 note) | `evidence/phase05/11_*` (38 passed), `screenshots/` | COMPLETE | State-only FR-12 browser flow (Phase 06) |
| Mutation analysis and CI quality gate (8) | Score, 2 custom operators, ≥ 15 survivors analysed; CI gates, blocked PR, documented fix PR | white-box-testing.md §7 (tables, Figure 7.1) | `evidence/phase04/mutation/`, `06-08_mutation_*` | PARTIAL | **CI quality gate, one blocked PR and one documented fix PR (Phase 07)** |
| Usability and accessibility (5) | 2 task tests, keyboard test, Lighthouse and axe before/after one fix | browser-testing.md §5-6 (task table, axe and Lighthouse before/after, fix diff) | `evidence/phase05/05_usability.json`, `axe/`, `lighthouse/`, `screenshots/a11y*` | COMPLETE | - |
| Defensive security (6) | Access matrix incl. ≥ 4 Playwright decisions, ZAP passive scan, control review, dependency audit | test-design.md §7 (plan); browser-testing.md (UC-05 E1/E2, UC-06 E2 decisions) | `evidence/phase05/` (browser access decisions) | PENDING | **Phase 06**: ZAP, control review, pip-audit, access-matrix report |
| Performance and recovery (5) | k6 against RC-03; one automated recovery test | release-criteria.md RC-03, G9 (plan) | - | PENDING | **Phase 06** |
| Defect management and root cause analysis (7) | Issues, triage, 5 Whys and fishbone ×2, Pareto | test-basis.md (DC-01, DC-02, OBS-01..16); progress-log.md (triage policy) | `evidence/phase03/09_probe_put.txt`, `tests/team/whitebox/test_dc02.py` | PARTIAL | **Triage DC-01/DC-02, open GitHub Issues, RCA and Pareto (Phase 08)** |
| Monitoring and test completion report (5) | GQM reports; completion report with release or hold decision | progress-log.md (GQM-01..03, weekly report) | - | PARTIAL | Completion report and release/hold decision (Phase 08) |
| Viva, live task and AI-use record (20) | Each member reruns and explains a test; live rule-change task; AI-use record | ai-use-log.md (complete to date) | Git history | PARTIAL | Viva and live-task rehearsal (Phase 08) |

## 2. Report elements per completed phase

✓ = in the documents (not only in evidence folders); figures are real 1920×1080 captures unless stated.

| Element | Phase 01 | Phase 02 | Phase 03 | Phase 04 | Phase 05 |
|---|---|---|---|---|---|
| Complete tables | ✓ role and UI tables | ✓ FR, BR, risks, PERT, criteria, RTM, DT, transitions | ✓ DT, transitions, coverage | ✓ coverage per function, CFG blocks, MCC, mutants | ✓ 30-flow results, usability, axe, Lighthouse |
| Actual test inputs | ✓ probe values | n/a (planning) | ✓ inputs per case (inventory, generated cases) | ✓ MCC rows | ✓ input column per flow |
| Expected vs actual, verdict | ✓ | n/a | ✓ | ✓ | ✓ |
| Test outputs | ✓ (`.txt` beside each figure) | n/a | ✓ | ✓ | ✓ |
| Screenshots with captions | ✓ Figures 1.1-1.11 (original 800 px captures), 2.1, 2.2, 4.1 | none needed (no fake screenshots) | ✓ Figures 5.1-5.5 | ✓ Figures 3.1, 3.2, 5.1, 6.1-6.4, 7.1 | ✓ Figures 5.1-5.6 (+ 60 in evidence) |
| Diagrams / graphs | - | ✓ state diagram (test-design Figure 3.1), 5×5 matrix | coverage tables | ✓ CFG (Figure 4.1) | before/after tables |
| Calculations | - | ✓ PERT, risk scores, GQM formulas | ✓ coverage metrics | ✓ V(G), coverage %, mutation score | ✓ timings |
| Defect evidence | OBS-01..07 | n/a | ✓ DC-01 (Figure 5.4), OBS-08..11 | ✓ DC-02, OBS-12, OBS-13 | ✓ OBS-14..16 |
| Traceability | ✓ | ✓ RTM | ✓ | ✓ | ✓ |
| Interpretation / conclusions | ✓ | ✓ | ✓ | ✓ §11 | ✓ §10 |
| Failed attempts kept | ✓ | ✓ audit corrections | ✓ runs 1-3, two capture attempts | ✓ mutation attempts, Sonar runs | ✓ runs 1-4, superseded files |

Large inventories for the appendix: the 77 generated cases (`tests/team/api/generated/cases.json`,
`evidence/phase03/generated_input_inventory.md`), the 27-function inventory (test-basis.md §5), all 22 surviving
mutants (white-box-testing.md §7.3), and the 30-flow result table (browser-testing.md §4).

## 3. Phases

| Phase | Owner | Status |
|---|---|---|
| 01 Environment and workflows | Student 1 | COMPLETE |
| 02 Requirements and test management | shared | COMPLETE (actual hours still to be recorded) |
| 03 API and test-data generation | Student 2 | COMPLETE |
| 04 White-box, static analysis, mutation | Student 1 | COMPLETE |
| 05 Use cases, usability, accessibility | Student 3 (use cases 2 per member) | COMPLETE |
| 06 Security, performance, recovery | Student 3 | PENDING |
| 07 CI quality gate, documented fix PR, blocked PR | Student 1 | PENDING |
| 08 Defect triage and RCA, completion report, final PDF, viva preparation | shared | PENDING |
