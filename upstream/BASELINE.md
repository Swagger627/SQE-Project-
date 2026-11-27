# Upstream baseline: Weblate 2026.11.2

| | |
|---|---|
| Upstream | https://github.com/WeblateOrg/weblate |
| Release tag | `weblate-2026.11.2` (annotated tag object `af79a01a9781cde0b0a3e89a3118c27e8fa4ec52`, published 2026-11-12) |
| Commit | `3562388dd005298e3d2c06562987dd3e07be1c89` |
| License | GPL-3.0-or-later (`LICENSE`; per-file SPDX headers, `REUSE.toml`) |
| Language and framework | Python ≥ 3.12 (`pyproject.toml`); Django 6.0.10, Django REST framework 3.18.3 |
| Imported into | `upstream/weblate/` (2,693 files, 42 MB); never modified |
| Running image | `weblate/weblate:2026.11.2.0` (digest `sha256:559bb57e…`): all 936 Python files of its installed `weblate` package are byte-identical to this commit (`evidence/phase01b/04_services.txt`) |

## Included and excluded paths

Every regular file of the commit is included, **except**:

| Excluded | Size | Reason |
|---|---|---|
| `docs/locales/` | 302 MB | Translations of the documentation into other languages (`.po`). The English documentation (`docs/**/*.rst`, images) is included. |
| `weblate/locale/` | 89 MB | Translations of Weblate's own user interface (`.po`/`.mo`). The English message ids are in the source code. No business logic is involved. Tests run in English. |
| `ChangeLog` (symbolic link to `docs/changes.rst`) | - | A symbolic link, not a file. Its target is included. |
| `scripts/spdx-license-list` (Git submodule) | - | A separate repository (SPDX licence list data), not part of the commit's own files |

All server-side code is included, so static analysis, unit tests, coverage, MCC/MC/DC and mutation work on
the same files the application runs:
- `weblate/**/*.py`;
- templates and static files;
- upstream tests;
- `pyproject.toml`, `uv.lock`, `manage.py`.

## How the copy was made

1. `git clone --depth 1 --branch weblate-2026.11.2 --filter=blob:none --no-checkout`.
2. A non-cone sparse checkout of `/*` excluding `!/docs/locales/` and `!/weblate/locale/`, with
   `core.autocrlf=false`.
3. Every regular file copied with `tar` into `upstream/weblate/`.

No `.git` directories, virtual environments, caches or downloaded dependencies are included. One included file
looks like a secret but is public upstream test data: `weblate/trans/tests/data/saml.key` is the SAML test key that
Weblate publishes for its own tests. `.gitignore` excludes `*.key` in general, with an explicit exception for that one
file, so the baseline stays complete.
`.gitattributes` marks `upstream/weblate/**` as `-text`, so Git never changes line endings.

## Verification

```powershell
python scripts/verify_upstream.py            # offline: every file against upstream/MANIFEST.txt
python scripts/verify_upstream.py --online   # also re-downloads GitHub's file list for the commit
```

`upstream/MANIFEST.txt` lists the Git blob SHA-1 of every included file. It was generated from **GitHub's own
tree listing** of the commit (`/repos/WeblateOrg/weblate/git/trees/3562388…?recursive=1`), not from the local
copy. The script hashes each local file the same way Git does and reports any missing, extra or modified file.
- **Result:** PASS, with 2,693 of 2,693 files identical, and the online check matching.
- **Tamper self-test:** one byte appended to `weblate/api/views.py` produced FAIL (`MODIFIED`). After restoring
  the file it produced PASS (`evidence/phase01b/02_upstream_verify.txt`).
