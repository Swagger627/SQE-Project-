# Environment: running InvenTree and our tests

Tested on Windows 11 with Docker Desktop (WSL2 backend), 2026-11-21.

## 1. Application stack (for API, browser, security and performance tests)

We use upstream's own compose files from the pinned commit
(`upstream/InvenTree/contrib/container/docker-compose.yml`, `.env`, `Caddyfile`). The only change
is `INVENTREE_TAG=1.7.3` in `.env`. Keep a local working copy in `local/inventree/`, which Git
ignores, then run:

```powershell
New-Item -ItemType Directory -Force local/inventree
Copy-Item upstream/InvenTree/contrib/container/docker-compose.yml, upstream/InvenTree/contrib/container/.env, upstream/InvenTree/contrib/container/Caddyfile local/inventree/
(Get-Content local/inventree/.env) -replace '^INVENTREE_TAG=stable$', 'INVENTREE_TAG=1.7.3' | Set-Content local/inventree/.env
Set-Location local/inventree
docker compose pull
docker compose run --rm inventree-server invoke update            # migrations and static files
docker compose run --rm inventree-server invoke dev.setup-test -i # load the public demo dataset (branch 1.7.x)
docker compose up -d                                              # UI at http://localhost/web/
```

### Reset to the demo baseline

```powershell
docker compose run --rm inventree-server invoke dev.delete-data --force
docker compose run --rm inventree-server invoke dev.setup-test -i
docker compose restart inventree-worker   # REQUIRED: the flush deletes the worker's scheduled tasks
```

Why the restart is needed: the flush empties `django_q_schedule`, and schedules are only re-registered
when an InvenTree process starts. Without the restart, the heartbeat stops and the worker health
check turns unhealthy (seen in Phase 04B). Any project roles and test users must be re-created after
a reset.

## 2. Our tests (white-box, coverage, mutation)

The image `sqe-inventree-test:1.7.3` is built from `docker/test/Dockerfile`. It is the official
1.7.3 image, pinned by digest, plus pytest, pytest-django, coverage and Cosmic Ray. It uses an
isolated SQLite test database and never connects to the application stack above.

```powershell
docker build -t sqe-inventree-test:1.7.3 docker/test
./scripts/run_team_tests.ps1          # tests/team with statement + branch coverage
./scripts/run_team_tests.ps1 -Fast    # same, using --nomigrations
```

Coverage output goes to `out/coverage/` (`coverage.json` includes per-function figures).

What is pinned: the base image is pinned by digest, and pytest, pytest-django, coverage and Cosmic Ray
are pinned by version. Their transitive dependencies are resolved when the image is built. The exact
set used for our results is recorded in `evidence/phase04b/11_test_image_pip_freeze.txt`. Docker
Desktop gives each build a new image ID (because of build-provenance metadata) even when every layer
comes from cache, so compare the package list rather than the image ID.
