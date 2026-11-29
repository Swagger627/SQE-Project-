# Declaration

## Academic integrity

We declare that this report and the repository it describes are our own group work for SE3002 Software Quality
Engineering (Fall 2026, Section C, Department of Software Engineering, FAST-NUCES; instructor Ms. Anum Kaleem). Every test result, pipeline run and screenshot in this report comes from a real execution against the
pinned Weblate release; failed runs and corrections are kept and reported. Evidence was not edited, except where a
redaction of personal data is stated (the Windows account name and one e-mail address in four evidence copies,
listed in Section 8.8). Upstream Weblate code was not changed: the one fix (DC-02) is a separate patch applied to a
copy, and Weblate's own tests are used only as a regression check of that patch.

## Use of generative AI

Generative AI was used, and every use is disclosed in the AI-use record (Appendix G). ChatGPT (OpenAI) planned the
phases, wrote the phase prompts and reviewed reports between phases. Claude Code (Claude Opus 5.5, Anthropic) carried
out the investigation, implementation, test runs and document drafting in the repository, following those prompts.
The students decided and approved each step, checked the outputs and remain responsible for everything submitted.
The record lists, for each use, the tool, the purpose, the output and what was checked or changed, including the
AI's mistakes and how they were corrected. The prompts are kept by the team.

| Student | Roll number | Owned area |
|---|---|---|
| Faseeh | 24I-3009 | Static analysis, white-box testing, mutation, CI |
| Mughees Hiader | 24I-3181 | API testing and automated test-data generation |
| Mazhar | 24I-3077 | Use cases, usability, accessibility, security, performance, recovery |

# Executive summary

This project applies software quality engineering to the **Translation and Review** module of **Weblate
2026.11.2**, an open-source web-based translation management system, pinned at commit `3562388d`. Two related
workflows were tested: **W1**, a translator saves a translation, and **W2**, a reviewer approves it or sends it
back. They share one record, the translation unit, and are governed by four business rules: a length limit (BR-01),
a two-condition approval decision (BR-02), protection of approved strings (BR-03) and text/state consistency
(BR-04).

**Planning.** Twelve functional requirements, a risk register of 13 product and 5 project risks on a 5×5 matrix,
three-point estimates (176.83 hours expected), three measurable release criteria and a traceability matrix guided
the work.

**Results.**

| Activity | Key result |
|---|---|
| API testing and data generation | 77 EP/BVA cases generated from a focused OpenAPI specification; 178 API tests passed, 2 strict expected failures document DC-01; a two-constraint specification change regenerated exactly the predicted cases |
| White-box testing | 100% statement (410/410) and branch (268/268) coverage of 22 business-logic functions; MCC 8/8 and MC/DC pairs on the critical permission module; CFG of F15 (V(G) 6, SonarQube 7, explained) |
| Mutation and static analysis | 275 mutants with 2 custom operators: 271 killed (98.5%), 100% without the 4 proven equivalent mutants; SonarQube gate on overall code |
| Use cases, usability, accessibility | 6 use cases, 30/30 flows automated in Playwright with read-back; 2 usability tasks and a keyboard test; one screen fixed (axe link-name 6 → 0, Lighthouse 88 → 91) |
| Security | 30/30 access decisions as specified; 7 controls verified; ZAP passive scans without a High alert; 219 dependencies audited (1 advisory, not reachable) |
| Performance and recovery | p95 73.4/76.4 ms (1 user) and 138.5/112.9 ms (5 users), 0% failures; database and cache outages left no partial or duplicate change |
| CI quality gates | every pull request runs all tests, the coverage gate, all 275 mutants, SonarQube and the integration suites; PR #1 (a weakened boundary test) was blocked by the mutation gate; PR #10 fixed defect DC-02 (failed before, passed after) |
| Defects | 23 items triaged: 8 confirmed defects (1 S2, 4 S3, 3 S4); DC-02 fixed and closed; two root-cause analyses; Pareto led by API-contract defects |

**Decision.** All three release criteria are met, no S1 or S2 defect is open, and all assessment gates are met. The
recommendation is to **release the tested scope with conditions** (Chapter 10): deploy with the DC-02 patch,
configure cache timeouts, enable HTTPS in production, and report the upstream defects. Actual effort hours were not
recorded and are reported as unknown.

# How to read this report

The report is self-contained: every result needed to assess the work is in the chapters and appendices. Repository
paths (for example `evidence/phase06/perf/`) identify the original files for reproduction; they are supplementary.

| Chapter | Content | Source documents (repository) |
|---|---|---|
| 1 | System, scope, workflows, business rules, test basis, environment | `report/src/ch01_intro.md`, `docs/workflows.md`, `business-rules.md`, `test-basis.md`, `environment.md` |
| 2 | Requirements, test plan, risks, estimation, test design, release criteria, traceability | `requirements.md`, `test-plan.md`, `risk-register.md`, `estimation.md`, `test-design.md`, `release-criteria.md`, `traceability.md` |
| 3 | API testing and automated test-data generation | `report/src/ch03_api.md`, `test-design.md` §5, `evidence/phase03/` |
| 4 | White-box testing, static analysis, mutation | `white-box-testing.md` |
| 5 | Use cases, browser automation, usability, accessibility | `use-cases.md`, `test-design.md` §6, `browser-testing.md` |
| 6 | Defensive security | `security-testing.md` |
| 7 | Performance and recovery | `performance-recovery.md` |
| 8 | CI quality gates, blocked and fix pull requests | `ci-defects-quality-gates.md` §1-8, 13-14 |
| 9 | Defect management, root-cause analysis, Pareto, GQM | `ci-defects-quality-gates.md` §9-12, `evidence/phase07/defects.json`, `progress-log.md` |
| 10 | Completion report and release decision | `completion-report.md` |
| A-H | Rubric audit, complete inventories, screenshots, AI-use record, reproduction | `rubric-audit.md`, CI artifacts of run 46267142724, `ai-use-log.md` |

**Methods and sources.** Equivalence partitioning and boundary-value analysis follow Myers, Sandler and Badgett
(2011); MC/DC follows Chilenski and Miller (1994); cyclomatic complexity McCabe (1976); mutation analysis DeMillo,
Lipton and Sayward (1978) and Jia and Harman (2011); three-point estimation the PERT method (Malcolm et al., 1959);
metrics the Goal Question Metric approach (Basili, Caldiera and Rombach, 1994); root-cause analysis the 5 Whys (Ohno,
1988) and the cause-and-effect diagram (Ishikawa, 1986); Pareto analysis Juran and Godfrey (1999); accessibility
WCAG 2.2 (W3C, 2023); and security testing the OWASP guidance (OWASP Foundation, 2021). Weblate's behaviour is taken
from its documentation and source (Weblate, 2026).

**Conventions.** Figures and tables are numbered per chapter. Section numbers of the source documents are kept
under the chapter number (for example, section 7 of the white-box document is Section 4.7). Where a document
refers to another one (for example `white-box-testing.md §7.4`), the reference was converted to the section of this
report. States are Weblate's numeric unit states: 0 empty, 10 needs editing, 11 needs rewriting, 20 translated,
30 approved, 100 read-only. S1-S4 and P1-P3 are the severity and priority scales of Section 9.3.

# Abbreviations

| Term | Meaning |
|---|---|
| API | Application programming interface (Weblate REST API) |
| BR | Business rule (BR-01-BR-04) |
| BVA | Boundary-value analysis (three-point: b − 1, b, b + 1) |
| CFG | Control-flow graph |
| CI | Continuous integration (GitHub Actions) |
| CMO | Custom mutation operator (CMO-1, CMO-2) |
| DC | Defect candidate, later confirmed (DC-01, DC-02) |
| DT | Decision table |
| EP | Equivalence partitioning |
| FR / NFR | Functional / non-functional requirement |
| GQM | Goal, question, metric |
| H, N | Hard length limit (1,200) and quality-check limit (20) of BR-01 |
| KLOC | Thousand lines of code |
| MC/DC | Modified condition/decision coverage |
| MCC | Multiple condition coverage |
| OBS | Observation recorded in the test basis |
| p95 | 95th-percentile response time |
| PERT | Program evaluation and review technique (three-point estimate) |
| PR | Product risk (PR-01-PR-13) or GitHub pull request (PR #1, #10, #11), by context |
| PJ | Project risk |
| RC | Release criterion |
| RCA | Root-cause analysis |
| UC | Use case |
| V(G) | Cyclomatic complexity |
| W1, W2 | Translate workflow, review workflow |
| ZAP | OWASP Zed Attack Proxy |
