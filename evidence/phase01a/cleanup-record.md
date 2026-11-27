# Phase 01A cleanup record: InvenTree retired (2026-11-28)

The project moved from InvenTree 1.7.3 (Build Orders) to Weblate (Translation and Review). This record lists
what was removed and what was kept. Git history was not changed. The five InvenTree commits (`b78f7d2` to
`1305376`) remain reachable from `main`.

## 1. Inspection before removal

- Repository `D:\SQE project`, branch `main`, remote `origin` = `https://github.com/Swagger627/SQE-Project-.git`.
  Local `HEAD` = `origin/main` = `1305376`, so nothing unpushed.
- Docker compose projects found:
  - `inventree`, running, config `D:\SQE project\local\inventree\docker-compose.yml`;
  - `civicpulse`, exited, config `D:\SCD\CivicPulse\compose.yaml`, which is **not ours**.
- InvenTree stored its data in a **bind mount** (`local/inventree/inventree-data`, 230 MB), not in a named
  Docker volume.
- The only anonymous volume (`58799b17…`) is mounted by `civicpulse-control-plane`, so it is **not ours**.

## 2. Docker resources removed

| Resource | Proof it was exclusively ours |
|---|---|
| Containers `inventree-proxy`, `-worker`, `-server`, `-db`, `-cache` (`docker compose -p inventree down`) | Compose project `inventree`, working dir inside this repository |
| Network `inventree_default` | Created by that compose project |
| Image `inventree/inventree:1.7.3` | Used only by the `inventree` project. No container used it after `down`. |
| Image `sqe-inventree-test:1.7.3` | Built by this project from `docker/test/Dockerfile`. No container used it. |

No `docker system prune`, `volume prune` or `builder prune` was run. Docker settings were not changed.

## 3. Docker resources deliberately preserved

| Resource | Reason |
|---|---|
| Images `postgres:17`, `redis:7-alpine`, `caddy:alpine` | Generic base images. Exclusive ownership cannot be proven, and Weblate's compose setup may use the same images. |
| Everything belonging to civicpulse, minikube, kind and rahbar (containers, volumes, networks, images, `python:3.12-slim`, `chromadb/chroma`) | Other projects |
| Build cache (5.6 GB, 166 entries) | Only removable with a global `builder prune`, which is not allowed. Left in place and reported. |

## 4. Files removed

**Tracked** (1,061 files, removed with `git rm` in the cleanup commit):

| Path | Files |
|---|---|
| `upstream/` (InvenTree source, `BASELINE.md`, `UPSTREAM_MANIFEST.txt`) | 945 |
| `evidence/phase04b`, `phase05`, `phase06a`, `phase06b`, `phase06c` | 84 |
| `tests/team/` (unit, API, generator, mutation configuration) | 17 |
| `docs/` (all except `ai-use-log.md`) | 11 |
| `scripts/` (`run_api_tests.ps1`, `run_team_tests.ps1`, `verify_upstream.py`) | 3 |
| `docker/test/Dockerfile` | 1 |

This includes the uncommitted, unfinished Phase 06D edits to six tracked files. They were abandoned with
the topic.

**Untracked or ignored** (never committed):

| Path | Size | Files |
|---|---|---|
| `local/inventree/` (compose file, `.env`, Caddyfile, InvenTree database and media) | 230 MB | 4,587 |
| `out/` (InvenTree scratch output and run logs) | 9.2 MB | 135 |
| 4 unfinished Phase 06D test files in `tests/team/api/` and 2 unfinished `docs/` pages | 52 KB | 6 |
| `local/sqe-test.env`, `local/sqe-test-accounts.env` (InvenTree test credentials) | 2 KB | 2 |

## 5. Kept

- `.git` (unchanged history and remote).
- `SQE_Final_Project Fall 2026.pdf`: blob `ac9cb100…` is identical to the committed version.
- `docs/ai-use-log.md`, extended with the topic change.
- `.gitignore`, reduced to a minimal generic version.
- `README.md`, rewritten for Weblate.
- One git-ignored planning file in `local/` (see `docs/ai-use-log.md`).

## 6. Disk space

| | Before | After |
|---|---|---|
| `D:` free | 55 GB | 55 GB |
| `C:` free | not recorded | 9.4 GB |
| Docker images (total) | 9.79 GB (30 images) | 7.61 GB (28 images) |
| Docker containers | 13 | 8 |

The freed image space is inside Docker Desktop's virtual disk, which does not shrink automatically.
`C:` has only 9.4 GB free, which is a risk for installing Weblate (see the final report).

## 7. Problems

- No cleanup step failed.
- The first `git rm` stopped because six tracked files had uncommitted edits. Nothing was removed by that
  attempt. It was repeated with `-f` after confirming that those edits were the abandoned Phase 06D work.
