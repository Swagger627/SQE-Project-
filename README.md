# Software Quality Engineering and Automated Testing of Weblate: Translation and Review

SE3002 Software Quality Engineering, Final Project, Fall 2026. Group of three students.

## System under test

| | |
|---|---|
| Application | [Weblate](https://github.com/WeblateOrg/weblate), an open-source, web-based translation management system (Python/Django, GPL-3.0) |
| Baseline | Release `weblate-2026.11.2`, commit `3562388dd005298e3d2c06562987dd3e07be1c89`, imported in `upstream/weblate/` (see [upstream/BASELINE.md](upstream/BASELINE.md)) |
| Running version | Docker image `weblate/weblate:2026.11.2.0`, whose code is identical to the baseline |
| Module | Translation and Review |
| W1: Translate | A translator saves a translation for an untranslated string; it becomes *Translated* |
| W2: Review | A reviewer approves the translation, or sends it back for editing; an approved string can then be changed only by reviewers |
| Shared record | The translation unit (its text and state). W1 writes it; W2 reads and changes it. |
| Roles | Translator, Reviewer |

## Documents

| Document | Content |
|---|---|
| [docs/workflows.md](docs/workflows.md) | W1/W2, API and browser paths, roles, observed permission matrix |
| [docs/requirements.md](docs/requirements.md) | FR-01 to FR-12 (6 per workflow), NFR-01 to NFR-04 |
| [docs/business-rules.md](docs/business-rules.md) | BR-01 to BR-04 with exact source |
| [docs/test-basis.md](docs/test-basis.md) | Sources, assumptions, observations, function inventory and white-box scope, feasibility |
| [docs/test-design.md](docs/test-design.md) | Decision tables, MCC/MC/DC, state transitions, BVA and API inventories, use cases, access matrix |
| [docs/test-plan.md](docs/test-plan.md) | Formal test plan |
| [docs/risk-register.md](docs/risk-register.md) | 13 product and 5 project risks, 5×5 matrix, risk-based strategy |
| [docs/estimation.md](docs/estimation.md) | Three-point estimates, effort log, provisional schedule |
| [docs/release-criteria.md](docs/release-criteria.md) | RC-01 to RC-03 and the mandatory assessment gates |
| [docs/traceability.md](docs/traceability.md) | Requirements → rules → source → risks → tests → evidence |
| [docs/progress-log.md](docs/progress-log.md) | GQM metrics, weekly reports, defect triage policy |
| [docs/environment.md](docs/environment.md) | Setup, fixture, reset, operational events |
| [docs/white-box-testing.md](docs/white-box-testing.md) | Phase 04: coverage, CFG, MCC/MC/DC, SonarQube, mutation |
| [docs/use-cases.md](docs/use-cases.md) | UC-01 to UC-06 specifications (2 per student) |
| [docs/browser-testing.md](docs/browser-testing.md) | Phase 05: Playwright flows, usability, accessibility before/after |
| [docs/security-testing.md](docs/security-testing.md) | Phase 06: role-access matrix, security controls, OWASP ZAP passive scans, dependency audit |
| [docs/performance-recovery.md](docs/performance-recovery.md) | Phase 06: k6 save latency against RC-03, recovery after a database or cache outage |
| [docs/ci-defects-quality-gates.md](docs/ci-defects-quality-gates.md) | Phase 07: CI pipeline and gate thresholds, blocked PR, documented fix PR, defect triage, RCA, Pareto, GQM |
| [docs/completion-report.md](docs/completion-report.md) | Phase 08: test completion report, residual risks, release decision |
| [docs/rubric-audit.md](docs/rubric-audit.md) | Phase 08: rubric (120 marks) to report-section audit |
| [report/output/FAST_NUCES_SQE_Weblate_Final_Project_Report.pdf](report/output/FAST_NUCES_SQE_Weblate_Final_Project_Report.pdf) | **The final report** (one self-contained PDF; source and build in `report/`) |
| [docs/report-readiness.md](docs/report-readiness.md) | Rubric item → result → document/figure → evidence → status |
| [docs/ai-use-log.md](docs/ai-use-log.md) | Required AI-use record |

## Setup and daily use (PowerShell, repository root)

Requires Docker Desktop and Python 3.12+ (standard library only).

```powershell
./scripts/weblate.ps1 init     # once: create local/weblate.env with random secrets
./scripts/weblate.ps1 up       # start Weblate on http://127.0.0.1:8080/
./scripts/weblate.ps1 seed     # create the SQE project, strings, users and teams (idempotent)
./scripts/weblate.ps1 verify   # check the fixture baseline
./scripts/weblate.ps1 reset    # restore the fixture baseline between test runs
./scripts/weblate.ps1 health   # container and API status
./scripts/weblate.ps1 test-api # run the API tests (pytest in the pinned test image)
python tests/team/api/generate_cases.py   # regenerate EP/BVA cases from the focused OpenAPI spec
./scripts/weblate.ps1 down     # stop (data is kept)
./scripts/whitebox.ps1 test   # white-box tests with statement + branch coverage (docs/white-box-testing.md)
./scripts/whitebox.ps1 mutate -PytestArgs permissions -Workers 8   # Cosmic Ray mutation run (validators | permissions)
./scripts/whitebox.ps1 sonar  # SonarQube Community analysis of the W1/W2 modules
./scripts/whitebox.ps1 down   # remove the throwaway test database and SonarQube
./scripts/browser.ps1 test -Desktop   # Playwright use cases, usability, accessibility on the real desktop (screenshots)
./scripts/browser.ps1 lighthouse      # Lighthouse audits of the W1/W2 screens
./scripts/whitebox.ps1 patched  # patched application: pinned Weblate + patches/weblate/*.patch (DC-02 fix)
bash scripts/ci/ci.sh whitebox   # the CI jobs on any Linux Docker host (image | whitebox | mutation <s> <n> <N> | patched)
./scripts/switch-student.ps1 2 # select the student doing the work (1, 2 or 3; docs/environment.md section 9)
python scripts/verify_upstream.py --online   # check upstream/weblate is unmodified
./report/build.ps1             # build the final report PDF (report/output/)
```

Test accounts and API tokens are written to `local/sqe-accounts.env`, which is git-ignored and never
committed. More detail: [docs/environment.md](docs/environment.md).

## Repository layout

| Path | Content |
|---|---|
| `upstream/weblate/` | Pinned Weblate source (unmodified), `upstream/BASELINE.md`, `upstream/MANIFEST.txt` |
| `deploy/weblate/` | Docker Compose file and settings template for the local stack |
| `docker/test/` | Test image (the pinned Weblate image plus pinned test tools) |
| `tests/team/api/` | API tests, focused OpenAPI spec, generator, generated cases, constraint demo, coverage report |
| `tests/team/whitebox/` | White-box tests of the 22 in-scope functions (Weblate's own test fixtures), MCC/MC/DC, CFG basis paths, call-path check, function-level coverage report |
| `tests/team/mutation/` | Cosmic Ray configurations, the two custom operators (CMO-1, CMO-2) and their self-test, run scripts, mutation report |
| `tests/team/sonar/` | SonarQube run script and result export |
| `tests/team/browser/` | Playwright use-case flows (UC-01 to UC-06), usability tasks, axe-core audits, Lighthouse runner |
| `deploy/weblate/a11y-fix/` | The documented accessibility fix (template override, diffs) used for the before/after measurement |
| `.github/workflows/ci.yml` | CI quality gates on every pull request and push to `main` (docs/ci-defects-quality-gates.md) |
| `patches/weblate/` | Reviewed fixes of confirmed Weblate defects, applied only to a copy (the patched application); `upstream/` stays pinned |
| `scripts/` | `ci/` (CI job scripts, configuration check, CI evidence helper), `weblate.ps1` (wrapper), `whitebox.ps1` (white-box tests, mutation, SonarQube), `browser.ps1` (Playwright, Lighthouse), `security.ps1` (control checks, ZAP, pip-audit), `performance.ps1` (k6, recovery), `evidence-shots.ps1` (report screenshots), `capture-screen.ps1` (full-screen evidence screenshots), `switch-student.ps1` (selects the student's GitHub account and Git author), `sqe_fixture.py` (seed/verify/reset), `verify_upstream.py`, `source_inventory.py` (function inventory), `check_docs.py` (document consistency checks), `defect_charts.py` (Pareto and fishbone figures) |
| `docs/` | Project documentation |
| `report/` | Final report: build script, styles, diagrams, new sections, the PDF (`report/README.md`) |
| `evidence/` | Saved outputs of each phase |
| `local/` | Git-ignored: secrets, accounts, scratch |

## Team areas

| Area | Owner |
|---|---|
| Static analysis, white-box testing, mutation, CI | Student 1 (Faseeh) |
| API testing and test-data generation | Student 2 (Mughees Hiader) |
| Use cases, usability, accessibility, security, performance, recovery | Student 3 (Mazhar) |
| Test management | Shared |

## History

The project was restarted on Weblate. An earlier attempt on InvenTree was retired; its commits remain in
the Git history (cleanup record: [evidence/phase01a/](evidence/phase01a/)). The assignment brief is
`SQE_Final_Project Fall 2026.pdf`.
