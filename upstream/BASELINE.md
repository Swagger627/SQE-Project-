# Upstream Baseline: InvenTree 1.7.3 (selective import)

This folder holds the **unmodified** upstream source that our project tests. Our own work lives
outside `upstream/`. See the root [README](../README.md).

## Source

| Item | Value |
|---|---|
| Original repository | https://github.com/inventree/InvenTree |
| License | MIT. Copyright (c) 2017 InvenTree Developers. The full text is in [`InvenTree/LICENSE`](InvenTree/LICENSE) and is kept unchanged. |
| Release tag | `1.7.3` (published 2026-11-17, built from branch `1.7.x`) |
| Exact commit | `67229e49308256def6b01806a2ee0cd81f52a7dc` |
| Import date | 2026-11-21 |
| Import method | GitHub source archive for the exact commit (`GET /repos/inventree/InvenTree/tarball/67229e4…`, SHA-256 `2b80ad7133e99da6633697464f3693d6501f1ccd123dfbf6690a1e9179c0a3d6`), extracted without the excluded paths below. No file was edited. |

## What was imported

The upstream commit contains **2,360 files**. **943 files (about 30 MB)** were imported into
[`InvenTree/`](InvenTree/), keeping their original paths. That covers the whole repository
except two paths:

| Imported (examples) | Purpose |
|---|---|
| `src/backend/InvenTree/**` | All Django apps (including `build`, `stock`, `part`, `users`, `generic`), settings, fixtures, migrations, upstream tests and translations |
| `src/backend/requirements*.txt`, `*.in` | Pinned Python dependency manifests (including the `-3.14` variants) |
| `pyproject.toml`, `tasks.py`, `codecov.yml` | Test and coverage configuration, and the `invoke` task runner |
| `contrib/` | Container files (Dockerfile, compose files, `.env` template) used to build the official image |
| `.github/`, `.devcontainer/`, `.vscode/` | Upstream CI and dev-environment definitions, kept for reference only (GitHub only runs workflows from the repository root `.github/`) |
| `src/performance/`, `config/`, `assets/`, root docs, `LICENSE` | Supporting files and notices |

## What was excluded, and why

| Excluded path | Files | Reason |
|---|---|---|
| `docs/` | 764 | User documentation, about 63 MB, mostly images. It is not executed by the backend or its tests. The project cites it by URL at the pinned commit instead. |
| `src/frontend/` | 653 | React user interface source, about 20 MB. Our selected workflows run through the backend; the browser UI comes pre-built in the official Docker image of the same release (see below). |

The import is **not identical to the full upstream repository**. It is the full repository minus
the two paths above. The excluded files are still listed in `UPSTREAM_MANIFEST.txt` so they stay
traceable.

## Relationship to the official Docker image

The running application (used for API, browser, security and performance testing) is the official
image `inventree/inventree:1.7.3`
(digest `sha256:bd58a1d1891dac39a19b5c40a7fa6bd9fc4d6752ae0bd69da4582a4afce5dfb7`). It was
built by upstream from this same release. The image contains the backend at
`/home/inventree/src/backend` plus the pre-built frontend. The source imported here is the same
backend code, kept in Git so that we can:

- run white-box tests, coverage and mutation testing against it;
- analyse it with SonarQube;
- make a documented fix later through a pull request, which shows up as a normal diff
  against this baseline.

## How to verify the source

```powershell
python scripts/verify_upstream.py           # offline: imported files vs. committed manifest
python scripts/verify_upstream.py --online  # also confirms the manifest matches GitHub
```

`UPSTREAM_MANIFEST.txt` lists every file of the upstream commit with its git blob hash, generated
from `GET /repos/inventree/InvenTree/git/trees/67229e4…?recursive=1`. The script fails if any
imported file is altered, missing or unexpected, or if a file appears inside an excluded path. It
ignores Python bytecode caches and accepts Windows CRLF line-ending conversion.

Any intentional change to upstream code (for example, the documented defect fix required by the
assignment) must be made through a pull request and listed in this file. The verification script
will then report that file as `ALTERED`, which is expected and must be explained.

## Intentional changes to the baseline

None so far.
