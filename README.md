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

Details: [docs/workflows.md](docs/workflows.md) (workflows, roles, permission matrix) and
[docs/test-basis.md](docs/test-basis.md) (the four business rules, sources, observations).

## Setup and daily use (PowerShell, repository root)

Requires Docker Desktop and Python 3.12+ (standard library only).

```powershell
./scripts/weblate.ps1 init     # once: create local/weblate.env with random secrets
./scripts/weblate.ps1 up       # start Weblate on http://127.0.0.1:8080/
./scripts/weblate.ps1 seed     # create the SQE project, strings, users and teams (idempotent)
./scripts/weblate.ps1 verify   # check the fixture baseline
./scripts/weblate.ps1 reset    # restore the fixture baseline between test runs
./scripts/weblate.ps1 health   # container and API status
./scripts/weblate.ps1 down     # stop (data is kept)
python scripts/verify_upstream.py --online   # check upstream/weblate is unmodified
```

Test accounts and API tokens are written to `local/sqe-accounts.env`, which is git-ignored and never
committed. More detail: [docs/environment.md](docs/environment.md).

## Repository layout

| Path | Content |
|---|---|
| `upstream/weblate/` | Pinned Weblate source (unmodified), `upstream/BASELINE.md`, `upstream/MANIFEST.txt` |
| `deploy/weblate/` | Docker Compose file and settings template for the local stack |
| `scripts/` | `weblate.ps1` (wrapper), `sqe_fixture.py` (seed/verify/reset), `verify_upstream.py` |
| `docs/` | Project documentation |
| `evidence/` | Saved outputs of each phase |
| `local/` | Git-ignored: secrets, accounts, scratch |

## Team areas

| Area | Owner |
|---|---|
| Static analysis, white-box testing, mutation, CI | Student 1 (Faseeh) |
| API testing and test-data generation | Student 2 (Mughees Hiader) |
| Use cases, usability, accessibility, security, performance | Student 3 |
| Test management | Shared |

## History

The project was restarted on Weblate. An earlier attempt on InvenTree was retired; its commits remain in
the Git history (cleanup record: [evidence/phase01a/](evidence/phase01a/)). The assignment brief is
`SQE_Final_Project Fall 2026.pdf`.
