# Environment

## 1. Machine (measured 2026-11-28)

| | |
|---|---|
| Host | One shared Windows 11 Pro laptop, 16 logical CPUs, 15.2 GB RAM |
| Docker | Docker Desktop 4.91.0, engine 29.8.0, WSL 2 backend. The VM gets 7.9 GB RAM and 16 CPUs. Its disk image `%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx` stays in its default location on C:. |
| Free space | C: 31.8 GB, D: 54.3 GB before deployment. The stack uses 2.5 GB of images (Weblate 1.91 GB, PostgreSQL 0.43 GB, Valkey 0.17 GB) and 0.26 GB of volumes. These fit into free room already inside Docker's disk image, so C: still had 31.8 GB free afterwards. |
| Memory in use | Weblate container about 1.9 GB, PostgreSQL 78 MB, Valkey 11 MB (idle, `docker stats`) |
| Host tools | Python 3.13 (standard library only for our scripts), PowerShell 5.1, Git, GitHub CLI |

## 2. Weblate stack

`deploy/weblate/docker-compose.yml` follows the official
[WeblateOrg/docker-compose](https://github.com/WeblateOrg/docker-compose) file at commit `c48b42db` (its
state on the release day of `weblate-2026.11.2`). Compose project name: `sqe-weblate`.

| Service | Image (pinned by tag and digest) | Role |
|---|---|---|
| `weblate` | `weblate/weblate:2026.11.2.0` | Web UI, REST API and Celery workers (one container). Published on **127.0.0.1:8080** only. |
| `database` | `postgres:18-alpine` (PostgreSQL 18.7) | Persistent storage |
| `cache` | `valkey/valkey:9.1.3` | Cache and Celery broker (Redis-compatible) |

Volumes: `sqe-weblate_weblate-data`, `_weblate-cache`, `_postgres-data`, `_redis-data`. Runtime versions:
Weblate 2026.11.2, Django 6.0.10, Django REST framework 3.18.3, Python 3.14.10.

Changes from the official file (each is commented in the compose file):
1. **Pinned images.** Exact tags and digests replace the floating `weblate/weblate`.
2. **Loopback port.** Port `127.0.0.1:8080:8080` follows the official README example, but listens on loopback only.
3. **Git-ignored settings.** Settings come from `local/weblate.env`, created from `deploy/weblate/environment.example`.
4. **Restart policy.** `unless-stopped` replaces `always`.

Settings that differ from the official `environment` file:
- `WEBLATE_REGISTRATION_OPEN=0`, so only the seed creates accounts;
- the site title and domain;
- the admin e-mail address;
- random passwords.

![Weblate stack health](../evidence/phase01b/screenshots/p01-01-stack-health.png)

*Figure 2.1. `./scripts/weblate.ps1 health`: the three pinned services (images by digest), Weblate healthy and its
API answering 200, followed by the pinned upstream baseline (`upstream/BASELINE.md`: tag `weblate-2026.11.2`,
commit `3562388…`). Full-screen capture, 2026-11-28; output in the `.txt` file beside the image.*

![Source integrity check](../evidence/phase01b/screenshots/p01-02-upstream-online.png)

*Figure 2.2. `python scripts/verify_upstream.py --online`: all 2,693 files of `upstream/weblate/` match the manifest
(0 missing, 0 extra, 0 modified), and the manifest matches GitHub's file list for commit `3562388`: PASS.*

## 3. Commands (PowerShell, from the repository root)

| Step | Command | What it does |
|---|---|---|
| 1 | `./scripts/weblate.ps1 init` | Creates `local/weblate.env` with random secrets (once; never overwrites) |
| 2 | `./scripts/weblate.ps1 up` | Pulls the pinned images if needed, starts the stack, waits for `/api/` (about 45 s) |
| 3 | `./scripts/weblate.ps1 health` | Container status and an API check |
| 4 | `./scripts/weblate.ps1 seed` | Creates or repairs the SQE users, project, component and team membership. Idempotent. |
| 5 | `./scripts/weblate.ps1 verify` | Checks the fixture is at its baseline. Exit code 1 if not. |
| 6 | `./scripts/weblate.ps1 reset` | Restores the SQE fixture to its baseline, then verifies |
| 7 | `./scripts/weblate.ps1 down` | Stops the stack. Data is kept. |
| 8 | `./scripts/weblate.ps1 test-api [-PytestArgs '...']` | Runs `tests/team/api` in the test image (built from `docker/test/Dockerfile` if missing) on the stack's network; JUnit to `out/api/junit.xml`, observations to `out/api/observations.jsonl`. `$env:SQE_CASES_FILE` runs another generated case file. |
| - | `python tests/team/api/generate_cases.py` | Regenerates `tests/team/api/generated/cases.json` from the focused spec |
| - | `python scripts/verify_upstream.py --online` | Checks that `upstream/weblate` is unchanged (see `upstream/BASELINE.md`) |

The web UI is at http://127.0.0.1:8080/. Accounts and API tokens are in the git-ignored
`local/sqe-accounts.env` (created by `seed`). `local/weblate.env` holds the admin password.

## 4. Fixture, seed and reset

`scripts/sqe_fixture.py` (standard library only). Everything it owns is named `sqe`. It uses only supported
Weblate mechanisms:
- the **Django ORM** through `weblate shell` in the container, for users, passwords and API tokens (the REST
  API cannot set passwords);
- the **REST API** as admin, for everything else.

No SQL is used.

Baseline (checked by `verify`):

| Item | Baseline |
|---|---|
| Project | `sqe-translation-test` (SQE Translation Test): `translation_review` on, `source_review` off, access control **Private** (100) |
| Component | `sqe-interface-strings` (SQE Interface Strings): gettext PO, `po/*.po`, base `po/sqe.pot`, source English, local repository (no remote VCS), enforced checks `["max-length"]`. Weblate also creates its automatic project glossary component. |
| Translation | Spanish (`es`). 5 strings, each untranslated (state 0, empty target), each with the flag `max-length:20` from `#, max-length:20` in the PO file. No suggestions. |
| Users | `sqe_translator`, a member of the project team **Translate** only; `sqe_reviewer`, a member of the project team **Review** only; `sqe_outsider` (added in Phase 03), signed in but in **no** project team. None is a superuser. |
| File storage | No pending changes. The PO file in the component's internal Git repository has an empty `msgstr` for all 5 strings. |

**Reset** repairs:
- user details, passwords and team membership;
- the project review setting;
- enforced checks;
- each changed unit, which goes back to state 0 with empty text through `PATCH /api/units/{id}/` as admin (the same
  validation path as normal edits);
- suggestions, which are deleted.

It then commits pending changes through `POST /api/components/…/repository/` (`operation: commit`), so the PO
file matches the database. Change history and translation memory entries are kept: Weblate keeps an audit
history, and reset does not delete it. Records outside the SQE project are never read for changes or modified.

A full database reset is **not** part of the routine. Should one ever be needed, use
`docker compose -f deploy/weblate/docker-compose.yml down -v` (deletes only the four `sqe-weblate_*`
volumes), then `up` and `seed`. Only do this with the team's approval.

![Fixture seed and reset](../evidence/phase01b/screenshots/p01-03-fixture-seed-reset.png)

*Figure 4.1. `sqe_fixture.py seed` on an existing fixture reports "nothing to change" (idempotent); `reset` then
restores and verifies the baseline: every unit untranslated (state 0, `max-length:20`), no suggestions, the
translator in "Translate", the reviewer in "Review", the outsider in no team, nothing pending, an empty PO file,
"FIXTURE AT BASELINE".*

## 5. Known environment issues

- **Docker Desktop stale-socket crash at start.** Fix: with Docker stopped, rename
  `%LOCALAPPDATA%\Docker\run` and `%LOCALAPPDATA%\docker-secrets-engine` to `.stale-<timestamp>`, then
  start Docker again.
- **PowerShell 5.1 and Docker's stderr.** It turns Docker's progress output on stderr into errors, so
  `scripts/weblate.ps1` checks exit codes instead (first `up` attempt in `evidence/phase01b/03_docker_up.txt`).
- **Isolated Python mode.** `python -I` ignores `PYTHONIOENCODING`, so use `-X utf8` when saving output with
  accented text.

## 6. Operational events

| Date | Event | Outcome |
|---|---|---|
| 2026-11-28 | **Synthetic password rotation.** The passwords of `sqe_translator` and `sqe_reviewer` had been used for interactive sign-in in Phase 01B, so they were rotated. Only their two `*_PASSWORD` lines were removed from `local/sqe-accounts.env`, then `seed` generated new values and set them on the server. | Checked through the real login form: the new passwords sign in and the old ones are refused. Admin and other accounts and the API tokens were unchanged. Fixture at baseline afterwards. No credential is stored in the repository; the result is kept in the git-ignored `local/rotation_check.txt`. |
| 2026-11-28 | **Credential exposure and rotation (Phase 03).** A failing test's traceback printed the synthetic `accounts` object into a saved run log (`evidence/phase03/02_handwritten_run1.txt`); a diagnostic also showed fragments in the working session. Nothing was committed or pushed. | The 4 values were redacted in the log. The passwords of `sqe_translator`, `sqe_reviewer` and `sqe_outsider` and the API tokens of those three and `admin` were rotated (tokens deleted through the Django ORM, then `seed`). Checked: 4 new tokens and 3 new passwords work; all old ones are refused. The admin password was not exposed. The test fixture's repr is now redacted. |
| 2026-11-28 | **Phase 04 Docker clean-up.** The SonarQube and mutation-worker containers were removed without `-v`, which left 118 anonymous volumes (created 07:48-08:38 UTC by this phase). | Removed by ID after checking their creation times; no global prune; the 6 other volumes (Weblate stack and pre-existing ones) kept. `scripts/whitebox.ps1` and `run_sonar.ps1` now remove their containers with `-v`. |

**To rotate again**, delete the two `SQE_*_PASSWORD` lines from `local/sqe-accounts.env` and run
`./scripts/weblate.ps1 seed`. The seed sets the server password whenever it differs from the stored value
(`scripts/sqe_fixture.py`, `USERS_CODE`).

## 7. Test tooling

| Need | Plan |
|---|---|
| API tests (**built in Phase 03**) | Image `sqe-weblate-test:2026.11.2` from `docker/test/Dockerfile`: `FROM` the pinned Weblate image (same digest), plus pytest 9.2.0 (Weblate's own pin). `requests` 2.34.2 and Python 3.14.10 come from the base image. 1.9 GB, almost all shared with the Weblate image. |
| White-box tests, coverage, mutation (**built in Phase 04**) | The same image, extended with Weblate's pinned test tools (pytest-django 4.14.0, coverage 7.17.3, pytest-cov 7.1.0, pytest-xdist 3.8.0, hypothesis, responses, standardwebhooks) and Cosmic Ray 8.9.0 (2.0 GB, shared layers). Unlike the Phase 02 plan, the tests do **not** use the stack's PostgreSQL: `./scripts/whitebox.ps1` starts a throwaway PostgreSQL (`sqe-unit-db`, same pinned image, tmpfs) on an internal network, so the SQE fixture database is never touched. The repository is mounted read-only; `CI_BASE_DIR=/tmp/sqe-unit`. Mutation runs copy the Weblate package to `/tmp/mut` inside disposable containers. See docs/white-box-testing.md §1. |
| SonarQube (**run in Phase 04**) | `sonarqube:26.10.0.133078-community` and `sonarsource/sonar-scanner-cli:12.4.0.4321_8.4.0` (pinned digests in `tests/team/sonar/run_sonar.ps1`), container `sqe-sonarqube` on 127.0.0.1:9000 with a 3 GB memory limit (2.6 GB used) and `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true`; run only while needed. The admin password is random and kept in the git-ignored `local/sonar.env`; each run uses a token that is revoked at the end. |
| Playwright, axe-core, Lighthouse (**built in Phase 05**) | Image `sqe-weblate-browser:1.65.1` (`docker/browser/Dockerfile`: `mcr.microsoft.com/playwright:v1.65.1-noble` pinned by digest, `@playwright/test` 1.65.1, `@axe-core/playwright` 4.14.0 with axe-core 4.14.0, `lighthouse` 13.6.0 from `package-lock.json`, scrot). Desktop mode (`./scripts/browser.ps1 test -Desktop`) runs the same suite with Node and Microsoft Edge on Windows and captures the whole screen with `scripts/capture-screen.ps1`. |
| k6, OWASP ZAP, pip-audit, recovery (**run in Phase 06**) | Containers pinned by digest, run only while needed: `zaproxy/zap-stable@sha256:9624669d…` (ZAP 2.17.0; baseline scan, and a daemon `sqe-zap` on the stack's network with its API on 127.0.0.1:8090 that the Playwright suite uses as a proxy through `SQE_PROXY`), `grafana/k6@sha256:3d8e5c7f…` (k6 v2.4.0), `python:3.13-slim@sha256:168d3a5d…` with pip-audit 2.10.0. Security control checks run in the test image (`tests/team/security/`). The recovery test runs on the laptop in the git-ignored venv `local/venv-phase06` (pytest 9.2.0), because it stops and starts the stack's containers. Commands: `./scripts/security.ps1 controls / zap-baseline / zap-flows / audit`, `./scripts/performance.ps1 k6 / recovery` (docs/security-testing.md, docs/performance-recovery.md). |
| CI (**built in Phase 07**) | GitHub Actions, GitHub-hosted `ubuntu-24.04` runners (private repository: 2,000 included minutes a month on GitHub Free; it was public for about two hours on 2026-11-29, when the recorded runs were made); actions pinned to commit SHAs (`actions/checkout` v7.0.1, `upload-artifact` v7.0.2, `download-artifact` v8.0.2). The jobs build the same test image and start the same stack and SonarQube images as the laptop (`scripts/ci/ci.sh`, `scripts/ci/sonar.sh`, PowerShell 7 for the stack scripts). Secrets exist only on the runner (`weblate.ps1 init` generates them; SonarQube's password and token are masked). Before the repository was made public, the whole history was scanned with gitleaks 8.28.0 (`zricethezav/gitleaks@sha256:cdbb7c95…`) and for the exact local secret values (`evidence/phase07/secret_scan_history.txt`). Details: docs/ci-defects-quality-gates.md. |

## 8. API rate limits in the test environment

Weblate throttles the REST API: 5,000 requests per hour per user and 100 per day anonymous (`settings_docker.py`
L1434-1437). In Phase 03, the admin setup account reached this limit across repeated runs (HTTP 429,
`evidence/phase03/03_all_api_run2.txt`).

`local/weblate.env` therefore sets `WEBLATE_API_RATELIMIT_USER_OVERRIDES={"admin":"100000/hour"}`, a supported
setting since 2026.10, documented in `docs/admin/install/docker.rst`. It is also in `deploy/weblate/environment.example`.
- **Who it applies to:** only the admin account that performs fixture setup and read-back. The tested roles
  (Translator, Reviewer, Outsider, anonymous) keep the defaults, so throttling remains testable in the security
  phase.
- **Client side:** the tests retry a 429 at most 5 times, honouring `Retry-After`, and report the count; run 5
  needed none.
- **Applying it to an existing stack:** add the line to `local/weblate.env`, then run
  `docker compose -f deploy/weblate/docker-compose.yml up -d weblate`.

## 9. Student accounts on the shared laptop

All three students work on one laptop. Before a student's work starts, select that student:

```powershell
./scripts/switch-student.ps1 1   # Faseeh (Swagger627)
./scripts/switch-student.ps1 2   # Mughees Hiader (MugheesHiader476)
./scripts/switch-student.ps1 3   # Mazhar (GitHub mazhar3077)
```

The script switches the GitHub CLI account (`gh auth switch`) and confirms it with `gh api user`. It sets the
repository-local Git author, using Student 1's existing commit address and the GitHub no-reply address for the
others. It checks that Git's github.com credential helper is the GitHub CLI, so a push uses the selected account.
It also reports the account's access to this repository. It exits with code 1 if the account cannot be verified.
It never commits, pushes or stores tokens, and never changes the global Git identity.

**Adding a student's account:** the student signs in with
`gh auth login --hostname github.com --git-protocol https --web` in their own browser session. They answer No
to the global Git setup question. Their login then goes into the script. Repository access needs a collaborator
invitation from the owner (Swagger627), which the student accepts.

| Phase | Owner selected at the start |
|---|---|
| 03 API testing and test data | Student 2 |
| 04 Static analysis, white-box, mutation, CI | Student 1 |
| 05, 06 Browser, usability, accessibility, security, performance, recovery | Student 3 |
| 07 CI, documented fix, defect triage | Student 1 (coordinator; CI and white-box lead) |
| 08 | The student who reviews and commits the final deliverables |

- **Before a commit:** run the script again for the owner, and commit only after that student has reviewed and
  approved the work.
- **Before a push:** check that the selected account has write access, and push only with explicit approval.
  Use a normal push, never a force push.
