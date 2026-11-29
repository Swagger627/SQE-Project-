# Test plan: Weblate 2026.11.2, Translation and Review

Version 1.1 (Phase 02, audited). Kept up to date at every phase. Changes are noted in §R.

## A. Objectives and scope

Verify that Weblate's translate (W1) and review (W2) workflows meet FR-01 to FR-12 and BR-01 to BR-04, and
assess quality, security, accessibility, performance and recovery as the SE3002 brief requires.
- **In scope:**
  - the translation unit (text and state) on the API path and the browser path;
  - the 22 in-scope server functions ([test-basis.md §5](test-basis.md#5-server-side-function-inventory-and-white-box-scope)).
- **Out of scope:**
  - suggestions and voting;
  - glossary, add-ons, VCS push, machine translation, billing;
  - source-string review;
  - administration beyond the review switch.

## B. Application and version

| | |
|---|---|
| Upstream | https://github.com/WeblateOrg/weblate, GPL-3.0 |
| Pinned release | Tag `weblate-2026.11.2`, commit `3562388`, copied unchanged in `upstream/weblate` (checked by `scripts/verify_upstream.py`) |
| Running stack | `weblate/weblate:2026.11.2.0` (its code is identical to the pinned commit), PostgreSQL 18, Valkey 9.1.3 |

## C. Workflow boundaries

- **W1:** a translator saves text and state for one unit.
- **W2:** a reviewer reads the **same** unit, approves it or sends it back.
- Both start and end at the unit (API `PATCH`/`GET /api/units/{id}/`, browser `/translate/…`). See
  [workflows.md](workflows.md).

## D. Test levels

| Level | What | Tools | Owner |
|---|---|---|---|
| Unit (white-box) | The 22 in-scope functions, 100% statement and branch coverage; MCC/MC/DC on F18 and BR-02 | pytest, pytest-django, coverage.py (test image) | S1 |
| Integration and API | REST endpoints with read-back of the shared unit; generated EP/BVA data | pytest + Requests, our OpenAPI spec and generator | S2 |
| System (browser) | 6 use cases (2 per member) with every flow | Playwright (Chromium in the container; Microsoft Edge for the desktop evidence runs) | S1, S2, S3 (S3 sets up) |
| Non-functional | Accessibility, security, performance, recovery | Lighthouse, axe-core, OWASP ZAP, pip-audit, k6, pytest | S3 |
| Static and quality gates | Metrics, mutation, CI gates | SonarQube, Cosmic Ray, GitHub Actions | S1 |

## E. Techniques (where each fits)

| Technique | Applied to |
|---|---|
| SonarQube; CFG and cyclomatic complexity | In-scope modules; hand CFG of F15 compared with SonarQube |
| Statement and branch coverage | 22 in-scope functions (gate G1) |
| MCC and MC/DC | F18 (BR-03, 3 conditions), F17/F20 (BR-02), F02 BR-04 decisions |
| Unit and integration testing | F-functions directly; API plus database read-back |
| EP and 3-point BVA | Every API input (test-design §4-5); N and H boundaries |
| OpenAPI-driven generation | Our spec for the selected endpoints → generator → generated pytest cases |
| Decision tables | DT-01 to DT-04 |
| State transitions | T01-T14 allowed, D01-D09 disallowed (≥ 1 per state) |
| Use-case testing | UC-01 to UC-06 in Playwright |
| Usability and accessibility | Lighthouse, axe-core, keyboard test, before and after one fix |
| Defensive security | Access matrix (≥ 4 Playwright decisions), ZAP passive, control review, pip-audit |
| Performance | k6, 1 and 5 users, 2 runs each, ≥ 60 s |
| Recovery | Database made unavailable before a save commits (test double), restore, retry, no duplicates |
| Mutation | Cosmic Ray on the in-scope modules; custom operators CMO-1 and CMO-2 |
| CI quality gates | GitHub Actions on every PR: SonarQube, all tests, mutation; blocking (implemented in Phase 07: `.github/workflows/ci.yml`, required check on `main`; [ci-defects-quality-gates.md](ci-defects-quality-gates.md)) |
| Defect management and RCA | GitHub Issues; 5 Whys and fishbone for ≥ 2 major defects; Pareto (Phase 07: 8 confirmed defects, issues #2-#9; only 1 major defect exists, so the second RCA is on an S3 defect) |

Depth follows the risk level ([risk-register.md](risk-register.md) §4). As the brief requires:
- each technique is applied wherever it fits W1 and W2, not just once;
- EP uses one invalid value per test;
- BVA tests just below, exactly at and just above every limit;
- each executable case is counted once within its test level.

## F. Responsibilities

Planned ownership only; nothing here implies the work is done.

| Who | Owns |
|---|---|
| Student 1 (Faseeh) | Coordination, baseline, SonarQube, white-box, MCC/MC/DC, mutation, CI; UC-01, UC-02 |
| Student 2 (Mughees Hiader) | OpenAPI spec, generator, generated API tests, DT and ST API tests; UC-03, UC-04 |
| Student 3 | Playwright setup, UC-05, UC-06, usability and accessibility, security, performance, recovery |
| Shared | Risk and test planning, defect triage and RCA, monitoring, completion report, final evidence audit |

## G. Environment

[environment.md](environment.md): the local Docker stack on 127.0.0.1:8080, plus the test image
(`FROM` the pinned Weblate image) for unit, coverage and mutation runs, with `CI_BASE_DIR` outside `upstream/`.
GitHub Actions uses the same images.

## H. Test data

Synthetic only: the SQE fixture (5 strings, `max-length:20`, enforced check, review on). Accounts:
`sqe_translator`, `sqe_reviewer` and `sqe_outsider`. Credentials live in the git-ignored `local/`.
- **Between test runs:** `./scripts/weblate.ps1 reset`.
- **Unit tests:** Weblate's own test fixtures in a separate test database.

## I. Entry criteria

- The upstream check passes.
- The stack is healthy.
- `verify` reports the fixture at baseline.
- The test documents are approved.
- For each level, its tools are installed in the test image.

## J. Exit criteria

- RC-01, RC-02 and RC-03 in [release-criteria.md](release-criteria.md).
- Gates G1-G10 reached, or a documented deviation.
- Every FR is FULLY VERIFIED or has a recorded reason.
- Open defects are triaged.

## K. Suspension criteria

Suspend testing for a level when any of the following happens:
- the upstream check fails (the source has changed);
- the fixture cannot be reset to baseline;
- the stack is unhealthy for more than 30 minutes;
- an S1 defect blocks a workflow;
- the free space on C: drops below 5 GB.

## L. Resumption criteria

- The cause is fixed and recorded.
- The upstream check, health and `verify` all pass again.
- The affected tests are rerun from the start of the level.

## M. Schedule

PROVISIONAL, 5 weeks; see [estimation.md](estimation.md#schedule-provisional-the-submission-date-is-not-recorded-in-the-brief-we-hold).

## N. Evidence required

Saved per phase under `evidence/phaseNN/`, with a README:
- command output;
- JUnit and coverage reports;
- screenshots;
- k6 raw output;
- ZAP, Lighthouse and axe reports;
- CI run links and the downloaded job logs (`evidence/phase07/ci/`).

Failed runs are kept. No credentials are saved.

## O. Defect management

See [progress-log.md §4](progress-log.md#4-defect-triage-policy). In short:
- GitHub Issues only after confirmation, with severity, priority, status and triage decision;
- RCA for at least 2 major defects;
- Pareto analysis from the recorded defects.

## P. Risks and assumptions

- Risks: [risk-register.md](risk-register.md).
- Assumptions A-01 to A-05: [test-basis.md §3](test-basis.md#3-assumptions-and-justifications).

## Q. Coverage of the marking rubric (120 marks)

| Rubric component | Marks | Where it is planned | Owner |
|---|---|---|---|
| System and scope | 5 | Phase 01 baseline and reset; workflows, requirements, business rules, test basis | S1 (shared docs) |
| Static analysis and metrics | 5 | SonarQube metrics; hand CFG of F15 compared (gate G6) | S1 |
| Test plan, estimation and traceability | 7 | This plan, estimation.md (actual vs estimate at the end), traceability.md | Shared |
| Risk register and exit criteria | 5 | risk-register.md, release-criteria.md | Shared |
| White-box unit testing | 16 | 22 in-scope functions at 100% (G1); MCC and MC/DC on F18 and BR-02 (G2) | S1 |
| API and integration testing | 10 | Generated EP/BVA, DT-01-04, T01-T14 and D01-D09, repeated requests, read-back, endpoint weaknesses (G3) | S2 |
| Automated test-data generation | 7 | Our OpenAPI spec, generator, regeneration after two constraint changes | S2 |
| Use case specification | 3 | UC-01 to UC-06 (test-design §6) | All (2 each) |
| Use case test automation | 6 | Every flow in Playwright with postcondition checks (G4) | All; S3 sets up |
| Mutation analysis and CI quality gate | 8 | Cosmic Ray with CMO-1 and CMO-2, 15+ survivors (G5); GitHub Actions gates, documented fix, blocked PR (G10) | S1 |
| Usability and accessibility evaluation | 5 | Lighthouse, axe-core, keyboard test, one fixed screen (G8) | S3 |
| Defensive security | 6 | Access matrix (≥ 4 Playwright decisions), ZAP passive, control review, pip-audit (G7) | S3 |
| Performance and recovery | 5 | k6 against RC-03; recovery test (G9) | S3 |
| Defect management and root cause analysis | 7 | GitHub Issues, 5 Whys and fishbone ×2, Pareto (progress-log §4) | Shared |
| Monitoring and test completion report | 5 | Weekly GQM reports; completion report with residual risk and a release or hold decision | Shared |
| Viva, live task and AI-use record | 20 | Each member reruns a test and explains it; live task rehearsal (rule change → predict failing tests and gate → change → show result); AI-use record kept from the start | All |
| **Total** | **120** | | |

## R. Reporting and change control

- **Reporting:** the weekly report and the GQM metrics in [progress-log.md](progress-log.md), then the
  completion report at the end.
- **Changing a requirement, rule, scope or exit criterion:**
  1. update the document;
  2. note the change in this section;
  3. rerun the affected tests.
- **Commits:** each phase is committed only after review, by the student who did the work.

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-11-28 | First plan for the Weblate topic |
| 1.1 | 2026-11-28 | Phase 02 audit: white-box scope 17 → 22 functions (F19, F22, F23-F25 added); transitions T13, T14; rubric coverage table (Q) |
| 1.2 | 2026-11-28 | Phases 03-05 executed: test image and `sqe_outsider` in use; white-box runs on a throwaway PostgreSQL (environment.md); desktop evidence runs in Microsoft Edge; rubric status tracked in report-readiness.md |
