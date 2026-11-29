# Phase 07 evidence: CI quality gates, blocked and fix pull requests, defect management (2026-11-29)

Explained in [docs/ci-defects-quality-gates.md](../../docs/ci-defects-quality-gates.md). CI logs and artifacts were
downloaded unchanged from the GitHub API (`gh run download`, `GET /actions/jobs/{id}/logs`); logs are gzipped, large
reports are gzipped, the Playwright HTML report is not kept (its JUnit is). Screenshots are real 1920×1080 captures
(GitHub pages signed out in Edge InPrivate; terminal windows for API output and saved logs).

| Folder / file | What it is |
|---|---|
| `ci/run-46253840837-main-first-failed/` | First pipeline run on `main` (`4a94c62`): all gates passed except the browser step (infrastructure: missing mount point), so "All quality gates" failed; `run.json` + all job logs |
| `ci/run-46255042714-main/` | Green run on `main` (`0ff9f10`): job logs; artifacts `whitebox` (JUnit, `function_coverage.md`, coverage XML/JSON gz), `mutation-gate` (12 shard sessions gz, `mutation_gate.md`), `sonarqube` (`gate_before.json` ERROR, `gate_after.json` OK, measures, issues), `integration` (API, browser, security JUnit), `release-bundle` (SHA256SUMS; the archive itself is not kept) |
| `ci/run-46256066435-pr1-blocked/` | PR #1 (deliberately weakened test): job logs; `mutation-gate/mutation_gate.md` (FAIL on S21) and the shard sessions |
| `ci/run-46256204841-pr10-before-fix/` | PR #10 commit `a62a584` (regression tests, no fix): job logs; `patched-application/` (JUnit, `application.diff` empty) |
| `ci/run-46257430739-pr10-cancelled/` | PR #10 commit `f3be0e8` (the fix), cancelled after 23 s by the next push |
| `ci/run-46257445024-pr10-after-fix/` | PR #10 commit `83dee55` (fix + LF rule): job logs; `patched-application/` (JUnit of white-box and Weblate tests, `application.diff` = the one-line change) |
| `ci/run-46259869029-pr11-docs/` | PR #11 (this documentation) commit `b356cff`: all gates green; `sonarqube/gate_definition.json` = the stored gate (4 default new-code conditions + the 6 overall-code conditions) |
| `gate-sensitivity/escape_hatch_check.txt` | GS-01: `check_ci_config.py` on a copy of the pipeline with 3 injected violations (exit 1) |
| `gate-sensitivity/coverage_gate_check.txt` | GS-02: coverage gate on the run's coverage.json with one F15 line and branch marked missing (exit 1) and unmodified (exit 0) |
| `defects.json` | Triage of all 23 items (classification, severity, priority, requirement, risk, expected, actual, reproduction, status) and the two RCAs; input of `scripts/defect_charts.py` |
| `figures/pareto.png`, `fishbone_dc02.png`, `fishbone_obs21.png` | Figures 7.12-7.14 (`python scripts/defect_charts.py evidence/phase07/figures`) |
| `triage/obs21_reproduction.json`, `obs21_root_cause.txt` | Second reproduction of OBS-21 (`tests/team/recovery/reproduce_obs21.py`) and the root-cause measurements (DNS, redis-py retry, Weblate log counts) |
| `triage/obs08_09_schema_check.txt` | OBS-08 and OBS-09 re-checked against the live `GET /api/schema/` |
| `triage/dc02_pinned_local.txt` | DC-02 on the pinned release (fix branch tests): observed behaviour passes, intended behaviour strict xfail, including the Fill read-only add-on path |
| `triage/dc02_patched_local_before_fix.txt`, `..._after_fix.txt` | `./scripts/whitebox.ps1 patched` on the laptop without the patch (4 failed: the 3 regression tests and `test_call_paths`, corrected afterwards) and with it (162 + 685 passed) |
| `visibility_restore.txt` | Repository restored to private: state before and after (API), effect on branch protection, PR #1 made a draft |
| `secret_scan_history.txt` | Secret scan of the whole Git history before the repository was made public |
| `screenshots/p07-01…11` (`.png`, `.txt` for terminal shots) | Figures 7.1-7.11; produced by `./scripts/evidence-shots.ps1 -Only p07-…` |

Superseded captures (not kept as figures): the first `p07-07` terminal capture failed on PowerShell 5.1 quoting of a
`jq` expression (now `scripts/ci/ci_evidence.ps1 protection`); the first `p07-02/03/04/06/09/10` captures showed
GitHub's "Sign in to view logs" page and summary anchors that did not scroll, so the saved logs are shown in a
terminal instead.

## Redactions before the repository was made public (2026-11-29)

Personal data that the evidence did not need was redacted in the current files; Git history was not rewritten, so
earlier commits still contain the original text. Nothing else in these files changed.

| File | Redaction |
|---|---|
| `evidence/phase01b/01_git_env.txt`, `evidence/phase04/04_sonar_run2.txt`, `evidence/phase03/screenshots/failed-attempts/p03-02-generator_attempt2.txt` | Windows account name in `C:\Users\…\` paths replaced by `<user>` (8 occurrences) |
| `evidence/phase03/screenshots/failed-attempts/p03-02-generator_attempt2.png` | the same account name covered by a dark box in one PowerShell error line (a failed-attempt capture, not a report figure) |
| `evidence/phase04/00_environment.txt` | Student 1's e-mail address replaced by `<Student 1 e-mail>` |
| `docs/environment.md` | Docker disk path written as `%LOCALAPPDATA%\…` |

Not redacted: commit author names and e-mail addresses (attribution; Students 2 and 3 use GitHub noreply addresses,
Student 1 a personal address) and Student 1's address in `scripts/switch-student.ps1`, which sets that attribution.
