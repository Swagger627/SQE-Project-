# Environment

## 1. Machine (measured 2026-11-28)

| | |
|---|---|
| Host | One shared Windows 11 Pro laptop, 16 logical CPUs, 15.2 GB RAM |
| Docker | Docker Desktop 4.91.0, engine 29.8.0, WSL 2 backend. The VM gets 7.9 GB RAM and 16 CPUs. Its disk image `C:\Users\fasee\AppData\Local\Docker\wsl\disk\docker_data.vhdx` stays in its default location on C:. |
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
| Users | `sqe_translator`, a member of the project team **Translate** only; `sqe_reviewer`, a member of the project team **Review** only. Neither is a superuser. |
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

**To rotate again**, delete the two `SQE_*_PASSWORD` lines from `local/sqe-accounts.env` and run
`./scripts/weblate.ps1 seed`. The seed sets the server password whenever it differs from the stored value
(`scripts/sqe_fixture.py`, `USERS_CODE`).

## 7. Planned test tooling (Phase 03 onward; not installed yet)

| Need | Plan |
|---|---|
| Unit tests, coverage, mutation | `docker/test/Dockerfile` `FROM weblate/weblate:2026.11.2.0` plus the pinned `test` dependency group and Cosmic Ray. Uses the stack's PostgreSQL (a separate `test_*` database) and `CI_BASE_DIR` outside `upstream/`. See test-basis §6. |
| SonarQube | Community server and scanner images, run only while needed (about 2 GB RAM), with `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true` |
| Playwright, Lighthouse, axe-core, k6, OWASP ZAP | Containers or Node tools under `tests/team/`, added in their phase |
