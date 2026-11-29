# Phase 08 evidence: final CI run on main used by the report (2026-11-29)

Artifacts of GitHub Actions run 46267142724 on `main` (commit `8e15216`, after PR #10 and PR #11), downloaded
unchanged with `gh run download`; large files are gzipped and the Playwright HTML report is not kept. The final
report (`report/output/`) builds Appendices B-E from these files.

| Folder | Content |
|---|---|
| `ci-main-46267142724/whitebox/` | JUnit, `function_coverage.md` (22 functions 100%/100%), coverage XML and JSON (gz) |
| `ci-main-46267142724/mutation-gate/` | the 12 shard sessions (gz) and `mutation_gate.md` (271/275, only the 4 equivalents survive) |
| `ci-main-46267142724/sonarqube/` | gate definition, gate before and after the reviewed false positive, measures |
| `ci-main-46267142724/integration/` | API, browser and security-control JUnit reports |
| `ci-main-46267142724/patched-application/` | JUnit of the white-box and Weblate tests on the patched application, the applied diff |
| `ci-main-46267142724/run.json` | the run record (jobs, times, conclusions) |
