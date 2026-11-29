# CI quality gates, blocked and documented-fix pull requests, defect management (Phase 07)

Phase 07, 2026-11-29. Shared phase coordinated by Student 1 (Faseeh, CI and white-box lead). Repository
`Swagger627/SQE-Project-` (public on the owner's approval since 2026-11-29 12:54 UTC; section 8 also records an earlier, unauthorised public period and its reversal), pinned Weblate 2026.11.2
(`3562388dd005298e3d2c06562987dd3e07be1c89`). Every result below comes from a real GitHub Actions run or a real local
run; the raw logs and data are in `evidence/phase07/` (index: [evidence/phase07/README.md](../evidence/phase07/README.md)).

## 1. Summary

| Rubric item (brief: "Mutation and CI quality gate", "Defect management and RCA") | Result | Status |
|---|---|---|
| GitHub Actions on every pull request: SonarQube, all tests, mutation | Workflow `.github/workflows/ci.yml` runs on every PR to `main` and every push to `main`: integrity, white-box tests, API, browser and security tests, all 275 mutants, SonarQube, patched-application tests | COMPLETE |
| Block merge and deployment on failures or below thresholds | Final job "All quality gates" fails when any gate fails or is skipped; it is the required check of `main` (branch protection, enforced for everyone including administrators); the deploy job runs only after it, only on `main`. Enforcement was tested as an administrator on a probe branch with the same rule: pushing PR #1's failing commit and deleting the branch were rejected (section 4.4) | COMPLETE |
| Thresholds justified from evidence | Coverage 100% / 100% of the 22 functions (Phase 04), mutation: only the 4 proven equivalent mutants may survive, all 275 executed (Phase 04), SonarQube gate on overall code (Phase 04 measures) (section 4) | COMPLETE |
| No escape hatches | `scripts/ci/check_ci_config.py` fails the run on `continue-on-error`, `\|\| true`, `\|\| :`, `\|\| exit 0`, `set +e`; verified to fail on injected violations (section 4.5) | COMPLETE |
| One pull request the pipeline blocked | PR #1: one weakened boundary value; all tests pass, coverage 100%, **mutation gate fails**, merge state `BLOCKED` while protection was enforced (section 6); now kept as a draft | COMPLETE |
| One documented fix through a PR, fails before, passes after | PR #10 fixes defect DC-02 (issue #2) with a reviewed patch to a copy of Weblate: run with the regression tests only **failed**, run with the fix **passed**; merged as `ecb7e96`, `main` run 46264870491 green, issue #2 closed (section 7) | COMPLETE |
| Defects logged with severity, priority, lifecycle, triage | 23 items triaged: 8 confirmed defects (GitHub issues #2-#9; #2 closed after its fix), 15 observations or not defects (section 9) | COMPLETE |
| RCA with corrective and preventive actions (2 × 5 Whys + fishbone) | DC-02 (S2, the only major defect) and OBS-21 (S3) (section 10) | COMPLETE (1 major defect exists, not 2; section 10) |
| Pareto analysis | 8 confirmed defects in 4 categories (section 11) | COMPLETE (small sample, section 11) |
| GQM and monitoring | GQM-01 12/12, GQM-02 3.05 per KLOC, GQM-03 0% (0 reopened of 1 closed); actual hours UNKNOWN (section 12) | PARTIAL (effort data missing) |

## 2. CI architecture

![Green pipeline on main](../evidence/phase07/screenshots/p07-01-main-run-green.png)

*Figure 7.1. GitHub Actions run 46255042714 on `main` (commit `0ff9f10`), signed out: every job passed in 10 min 59 s
and the deploy job published the release bundle. The graph shows the order: integrity first; white-box, the 12
mutation shards and the integration tests in parallel; SonarQube after white-box (it needs the coverage report); the
mutation gate after all shards; "All quality gates" after everything; deploy last.*

| Job | Trigger and order | Command (same tools and images as on the laptop) | Fails when |
|---|---|---|---|
| Integrity | every PR to `main`, every push to `main`, manual | `python3 scripts/verify_upstream.py`; `scripts/ci/check_ci_config.py`; `scripts/check_docs.py`; `docker compose ... config` | a pinned Weblate file differs from `upstream/MANIFEST.txt` (2,693 files); an escape hatch, an unpinned action or image; an inconsistent document; an invalid compose file |
| White-box tests and coverage gate | after Integrity | `bash scripts/ci/ci.sh whitebox` (= `./scripts/whitebox.ps1 test` + `function_coverage.py --gate`) in `sqe-weblate-test:2026.11.2` with a throwaway PostgreSQL | a test fails; any of the 22 in-scope functions below 100% statements or branches; scope not exactly 22 functions |
| Mutation `<session>` shard `<n>` (12 jobs) | after Integrity, in parallel | `bash scripts/ci/ci.sh mutation <validators\|permissions> <n> <4\|8>`: Cosmic Ray 8.9.0 with the core operators and CMO-1, CMO-2 on one shard of the session (`tests/team/mutation/run_shard.sh`, `shard.py`) | the operator self-test or the baseline (unmutated tests) fails, or a mutant ends abnormally |
| Mutation gate | after all shards | `tests/team/mutation/mutation_gate.py` combines the 12 sessions | a killable survivor; a listed equivalent mutant no longer survives; a mutant missing, run twice or abnormal; total ≠ 275 |
| SonarQube | after White-box | `bash scripts/ci/sonar.sh`: SonarQube Community 26.10 and scanner 12.4 (pinned digests) on the runner, gate "SQE overall code", `tests/team/sonar/ci_gate.py` waits for the result | gate status not OK after the analysis (section 4.3) |
| API, browser and security tests | after Integrity | `./scripts/weblate.ps1 init/up/seed/verify/test-api/reset`, `./scripts/browser.ps1 test`, `./scripts/security.ps1 controls`, `weblate.ps1 verify` (PowerShell 7 on the Linux runner) | any API, Playwright or control test fails; the fixture is not back at its baseline |
| Patched application (added by PR #10, on `main` since `ecb7e96`) | after Integrity | `bash scripts/ci/ci.sh patched` (`tests/team/whitebox/run_patched.sh`) | a patch does not apply; a white-box test fails with `SQE_APPLICATION=patched`; a Weblate test of the patched code fails |
| All quality gates | always, after all of the above | checks `needs.*.result` | any gate not `success` (failed, **skipped** or cancelled) |
| Deploy | after All quality gates, only on a push to `main` | `git archive` of the stack definition, tests, scripts, documents and the baseline manifest + SHA-256 (artifact `release-bundle`) | never runs for a PR or after a failed gate |

Design decisions:

- **Same environment as the laptop.** The CI runs the pinned test image (`docker/test/Dockerfile`, `FROM` the
  pinned Weblate image) and the same stack (`deploy/weblate/docker-compose.yml`); results are comparable with
  Phases 03-06. No second dependency set is maintained.
- **Hosted runners are enough.** GitHub-hosted `ubuntu-24.04` runners run the whole stack, SonarQube Community and
  the browser image. No self-hosted runner and no access to the laptop were needed.
- **A skipped gate is a failed gate.** A job skipped because an earlier job failed would count as passed for branch
  protection, so "All quality gates" (`if: always()`) fails on any result other than `success`.
- **Actions pinned to commit SHAs, images pinned by digest**, both enforced by `check_ci_config.py`.
- **Measured cost** (from the run records in `evidence/phase07/ci/*/run.json`): about 11-14 minutes wall time and
  106-120 job-minutes per full run (6 recorded runs). On the former private plan (2,000 free minutes a month) that
  would allow about 17 runs a month (risk PJ-03). As a public repository the minutes are free; one run
  (46263181749) ran while the repository was private and took 12 min 10 s.

## 3. Real GitHub Actions runs

| Run | Event, branch, commit | Result | Wall time | What it shows | Evidence |
|---|---|---|---|---|---|
| [46253840837](https://github.com/Swagger627/SQE-Project-/actions/runs/46253840837) | push, `main`, `4a94c62` (pipeline added) | **failure** | 12 min 47 s | First run. Integrity, white-box + coverage gate, SonarQube, all 12 mutation shards and the mutation gate passed. The browser step failed on infrastructure: Docker could not create the `node_modules` mount point inside the read-only mount on a fresh checkout. Not a test result; fixed in `0ff9f10` | `ci/run-46253840837-main-first-failed/` |
| [46255042714](https://github.com/Swagger627/SQE-Project-/actions/runs/46255042714) | push, `main`, `0ff9f10` | **success** | 10 min 59 s | Every gate green on the pinned release; deploy ran | `ci/run-46255042714-main/`, Figures 7.1-7.4 |
| [46256066435](https://github.com/Swagger627/SQE-Project-/actions/runs/46256066435) | PR #1, `demo/blocked-weakened-boundary-test`, `0d5610b` | **failure** | 11 min 14 s | Blocked PR (section 6) | `ci/run-46256066435-pr1-blocked/`, Figures 7.5-7.7 |
| [46256204841](https://github.com/Swagger627/SQE-Project-/actions/runs/46256204841) | PR #10, `fix/dc02-read-only-original-state`, `a62a584` | **failure** | 14 min 30 s | Documented fix, before: regression tests without the fix | `ci/run-46256204841-pr10-before-fix/`, Figure 7.9 |
| [46257430739](https://github.com/Swagger627/SQE-Project-/actions/runs/46257430739) | PR #10, `f3be0e8` | cancelled | 23 s | The fix commit; cancelled by the concurrency rule when `83dee55` was pushed 12 s later (line-ending rule for patches, section 7) | `ci/run-46257430739-pr10-cancelled/` |
| [46257445024](https://github.com/Swagger627/SQE-Project-/actions/runs/46257445024) | PR #10, `83dee55` | **success** | 12 min 20 s | Documented fix, after: all gates green including the patched application | `ci/run-46257445024-pr10-after-fix/`, Figure 7.10 |
| [46263181749](https://github.com/Swagger627/SQE-Project-/actions/runs/46263181749) | PR #11, `524bcd5` | **success** | 12 min 10 s | The only run while the repository was private (2,000-minute plan); all gates green | GitHub |
| [46264870491](https://github.com/Swagger627/SQE-Project-/actions/runs/46264870491) | push, `main`, `ecb7e96` (PR #10 merged) | **success** | 12 min 39 s | DC-02 fix on `main`: every gate including the patched application; deploy ran | GitHub |
| [46259869029](https://github.com/Swagger627/SQE-Project-/actions/runs/46259869029) | PR #11 (this documentation), `b356cff` | **success** | 10 min 41 s | All gates green; first run that exports SonarQube's stored gate definition | `ci/run-46259869029-pr11-docs/` |

## 4. Quality gates and thresholds

| ID | Requirement / risk | Gate | Threshold | Justification (evidence) | Actual on `main` (run 46255042714) | Verdict |
|---|---|---|---|---|---|---|
| QG-01 | G10; all FRs | All tests | 0 failures (white-box, API, browser, security, patched application) | A failing test is a failed requirement check | white-box 161 passed + 1 strict xfail (DC-02); API 180 (178 passed + 2 strict xfail DC-01); browser 47/47; controls 11/11 | PASS |
| QG-02 | G2, G10; PR-01-PR-04 | Coverage of the 22 in-scope functions | **100%** statements and **100%** branches, exactly 22 functions | Reached in Phase 04 (410/410, 268/268); every line of the business rules is tested, so any loss is a removed or weakened test | 410/410, 268/268 | PASS |
| QG-03 | G5, G10; BR-01-BR-03 | Mutation of `trans/validators.py` and `auth/permissions.py` | every executed mutant killed except the **4 reviewed equivalent mutants** (S03, S10, S14, S17); exactly **275** mutants executed | Phase 04 final result 271/275 with the 4 equivalents proven (white-box-testing.md §7.4); a lower bar would let a killable mutant pass unnoticed | 271/275 = 98.5%; 271/271 = 100% without the equivalents | PASS |
| QG-04 | G3, G10; PR-13 | SonarQube "SQE overall code" | ratings A for reliability, security, maintainability and security review; duplication ≤ 3%; coverage of the 9 modules ≥ 34% | Phase 04 measures on the same scope: A/A/A, 0.1% duplication, 34.7% coverage; security C only because of the reviewed false positive S2077 (OBS-13) | gate ERROR before review (security C), **OK** after the one reviewed false positive was resolved | PASS |
| QG-05 | G10 | Integrity | pinned source unchanged; no escape hatch; pinned actions/images; documents consistent | Reproducibility and "no escape hatches" (brief) | all pass | PASS |

### 4.1 Coverage gate

`function_coverage.py --gate` reads coverage.py's JSON report and maps every statement and branch to the function
bodies from the pinned source's AST (the same function inventory as test-basis.md §5). The 5 measured-only functions
(F01, F05, F06, F26, F27, no decision or outside the rules) are listed in the script and in test-basis.md §5; nothing
else is excluded, no pragma is added, and the gate fails if the scope is not exactly 22 functions.

![Coverage gate](../evidence/phase07/screenshots/p07-02-coverage-gate.png)

*Figure 7.2. Saved log of the white-box job of run 46255042714 (downloaded from the GitHub API, shown in a terminal
because GitHub hides job logs from signed-out visitors): 161 passed, 1 xfailed; the coverage report; COVERAGE GATE
PASSED, 410/410 statements and 268/268 branches.*

### 4.2 Mutation gate

The PR gate runs the **full** mutation analysis, not a subset: the two Cosmic Ray sessions of Phase 04 (all
operators, the line filters of the business-rule functions, the same test command) are split into 12 shards
(`shard.py` deals the mutants round-robin by their identity; 4 shards of 91 `validators` mutants, 8 of 184
`permissions` mutants). Each shard first runs the operator self-test and the baseline (tests must pass unmutated)
and checks that the copy of the source is restored. The gate then requires completeness (each of the 275 mutants
executed exactly once) and accepts a survivor only if it is listed in `tests/team/mutation/equivalent_mutants.json`,
which names each equivalent mutant by operator, occurrence, line and column with its proof:

| ID | Mutation | Why it is equivalent (Phase 04 proof) | Supporting check |
|---|---|---|---|
| S03 | F15 L109 `==` → `is` | The lists are never the same object; for equal lists every later check is false, so the result equals the early return | line-by-line reading |
| S10 | F19 L673 drop `project and` | `project` is always a saved Project, which is always truthy | `test_s10_project_is_never_none` |
| S14 | F19 L756 drop `translation.suggestion_voting` | Auto-accept > 0 with voting off is refused on every input path | `test_s14_auto_accept_requires_voting_on_every_input_path` |
| S17 | F19 L757 `> 0` → `!= 0` | Both sources are PositiveSmallIntegerField; negative values cannot be stored | `test_s17_negative_auto_accept_cannot_be_stored` |

The equivalent mutants are not counted as killed: the gate reports both scores (98.5% over all mutants, 100% without
the 4 equivalents). Because the full run takes only about 7-10 minutes on 12 parallel runners, there is no difference
between a PR gate and a full scheduled run: every PR and every push runs all 275 mutants. The gate was checked
against the saved Phase 04 run-1 sessions (before the kill tests): it reports exactly the 18 killable survivors of
that run (253/275) and fails (`evidence/phase07/gate-sensitivity/`).

![Mutation gate passed](../evidence/phase07/screenshots/p07-03-mutation-gate-pass.png)

*Figure 7.3. Saved log of the mutation gate of run 46255042714: 91 + 184 = 275 mutants executed on 12 shards, only the
4 reviewed equivalent mutants survived, 271/275 = 98.5%, 271/271 = 100% without them; MUTATION GATE PASSED.*

### 4.3 SonarQube

Feasibility: SonarQube Community 26.10 (2.5 GB image) starts on a GitHub-hosted runner in about one minute with
`SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true`; a whole analysis job takes about 2 minutes. Every CI server is new, so
every analysis is a **first analysis**: the default "Sonar way" gate has only new-code conditions, which are never
evaluated on a first analysis (that is why the Phase 04 gate said OK without checking anything). The CI therefore
creates the gate "SQE overall code" with conditions on **overall** code:

| Condition (metric, operator, error threshold) | Phase 04 value | Why this threshold |
|---|---|---|
| `software_quality_reliability_rating` > 1 (worse than A) | A, 0 issues | no reliability issue in the W1/W2 modules |
| `software_quality_security_rating` > 1 | C (one issue, S2077, reviewed false positive OBS-13) | any security issue other than a reviewed false positive fails |
| `software_quality_maintainability_rating` > 1 | A | keep A |
| `security_review_rating` > 1 | A (0 hotspots) | an unreviewed hotspot fails |
| `duplicated_lines_density` > 3 | 0.1% | Sonar way's duplication limit applied to overall code |
| `coverage` < 34 | 34.7% (9 whole modules; the tests target only the W1/W2 functions) | no-regression floor at the measured value; the coverage requirement itself is QG-02 |

SonarQube also adds its 4 default new-code conditions to a new gate (`new_coverage` < 80, `new_duplicated_lines_density`
> 3, `new_security_hotspots_reviewed` < 100, `new_violations` > 0); the stored definition (10 conditions) is exported
by the job since run 46259869029 (`evidence/phase07/ci/run-46259869029-pr11-docs/sonarqube/gate_definition.json`). On a
first analysis these 4 have no value and cannot fail, so they are reported but not counted as a check.

The scanner analyses the 9 pinned modules that hold the 22 functions (tests: `tests/team`, coverage: the white-box
XML of the same run). `ci_gate.py` then records the gate **before** any review, resolves only the issues listed in
`tests/team/sonar/reviewed_issues.json` (rule + file + line must match exactly one open issue, otherwise the step
fails; the justification is added as a comment) and fails unless the recomputed gate is OK.

![SonarQube gate](../evidence/phase07/screenshots/p07-04-sonar-gate.png)

*Figure 7.4. Saved log of the SonarQube job of run 46255042714: the six gate conditions; before the review the gate is
**ERROR** (security rating 3 = C, the S2077 finding); after resolving that one reviewed false positive it is OK
(security rating A, 0 security issues). Measures: coverage 34.7%, duplication 0.1%, 1 maintainability issue (S3516,
also reviewed in OBS-13, does not affect rating A).*

### 4.4 Branch protection

Configured on 2026-11-29 at about 11:11 UTC by the repository owner (Swagger627) while the repository was public
(section 8); **not enforced since 12:30:56 UTC**, when the repository was made private again:

| Setting | Value |
|---|---|
| Required status check | `All quality gates` (GitHub Actions) |
| Applies to administrators | yes (`enforce_admins`) |
| Force pushes / deletion of `main` | not allowed |
| Required reviews | none (three students share one machine; review is recorded in the PR instead) |

**Workflow failure versus merge block.** A failing workflow alone only marks the commit red; GitHub can still merge
it. The merge is prevented by the branch protection rule: while the required check is not successful, the PR's merge
state is `BLOCKED` (Figure 7.7), also for administrators. This was verified on PR #1 while the rule was enforced.

**History of the rule.** The rule was enforced from about 11:11 UTC on 2026-11-29 while the repository was public.
When the repository was made private again at 12:30:56 UTC (section 8), GitHub Free stopped enforcing it and then
removed it (`GET /branches/main/protection`: 403, later 404 "Branch not protected"); PR #1's merge state changed from
`BLOCKED` to `UNSTABLE`, so PR #1 was converted to a draft as a safeguard. After the owner approved a public
repository (12:54:37 UTC), the same rule was created again and enforcement was **tested**, not inferred: on a
throwaway branch with the identical rule, as an administrator, pushing PR #1's commit `0d5610b` was rejected
("GH006: Protected branch update failed ... Required status check "All quality gates" is failing"), and deleting the
branch was rejected ("Cannot delete this branch"); a force-push was also rejected (GitHub named the failing check as
the reason; force pushes are disabled in the rule). The probe branch was then removed. `GET /branches/main` reports
`protected: true` with enforcement level `everyone`; PR #1, marked ready for the check, showed `mergeable_state:
blocked` and was returned to draft (`evidence/phase07/visibility_restore.txt`).

### 4.5 Gate sensitivity checks (local, real tool runs on modified input)

| ID | Gate | Input | Expected | Actual | Verdict | Evidence |
|---|---|---|---|---|---|---|
| GS-01 | Escape-hatch check | copy of the pipeline with `continue-on-error: true` on the white-box step, `set +e` in `sonar.sh`, `actions/checkout@v7` | exit 1 with each violation | 2 escape hatches and 8 unpinned `uses:` reported, exit 1 | PASS | `gate-sensitivity/escape_hatch_check.txt` |
| GS-02 | Coverage gate | coverage.json of run 46255042714 with one executed line (L122) and branch (L119→L122) of F15 marked missing | FAIL naming F15 | "F15 ... statements 11/12, branches 7/8 ... COVERAGE GATE FAILED", exit 1; unmodified file PASSED | PASS | `gate-sensitivity/coverage_gate_check.txt` |
| GS-03 | Mutation gate | Phase 04 run-1 sessions (before the kill tests) | FAIL with the 18 killable survivors | 253/275, 18 "killable survivor" lines, MUTATION GATE FAILED | PASS | section 4.2 |
| GS-04 | Mutation gate in CI | PR #1 (section 6) | FAIL on S21 | FAIL on S21 only | PASS | Figure 7.6 |
| GS-05 | SonarQube gate | every CI analysis before the review step | ERROR (S2077) | ERROR, then OK after the reviewed false positive | PASS | Figure 7.4 |

## 5. Source integrity of the pipeline

`upstream/weblate` is never changed: the integrity job verifies all 2,693 pinned files on every run, the test
containers mount the repository read-only, mutation works on a copy, and the patched application (section 7) is a
copy too. The only project change to Weblate's behaviour is `patches/weblate/0001-...patch`, reviewed in PR #10.

## 6. Blocked pull request (PR #1)

PR [#1](https://github.com/Swagger627/SQE-Project-/pull/1) "DEMO (must be blocked): weaken the auto-accept boundary
test", branch `demo/blocked-weakened-boundary-test`, commit `0d5610b`, author Faseeh (Swagger627). It must never be
merged; it stays open as evidence.

**Change (the whole diff):**

```diff
--- a/tests/team/whitebox/test_mutation_kills.py
+++ b/tests/team/whitebox/test_mutation_kills.py
@@ def test_p_autoaccept_threshold_one(self):
         # kills `suggestion_autoaccept > 1` (L757): auto-accept after a single vote already blocks direct saving
-        self.set_component(suggestion_voting=True, suggestion_autoaccept=1)
+        self.set_component(suggestion_voting=True, suggestion_autoaccept=2)
```

The edit looks harmless (a "more typical" value) and every test still passes, but it removes the boundary value
that kills mutant S21 (`suggestion_autoaccept > 0` → `> 1`, `auth/permissions.py` L757, `core/NumberReplacer`), the
BVA gap found in Phase 04.

| ID | Requirement / risk | Input / action | Expected | Actual | Verdict | Evidence |
|---|---|---|---|---|---|---|
| BP-01 | G10; FR-09, PR-01 (BR-03 auto-accept rule) | PR #1 opened; run 46256066435 | white-box tests pass, coverage gate passes | 161 passed, 1 xfailed; 410/410, 268/268 | PASS (as expected) | Figure 7.6 |
| BP-02 | G5, G10 | same run, mutation gate | FAIL: S21 survives | 270/275 (98.2%), 270/271 = 99.6% without equivalents; "killable survivor core/NumberReplacer occurrence 2 at auth/permissions.py L757 col 48"; MUTATION GATE FAILED | PASS (gate caught it) | Figure 7.6 |
| BP-03 | G10 | same run, other gates | Integrity, SonarQube, API/browser/security pass | all passed | PASS | Figure 7.5 |
| BP-04 | G10 | "All quality gates", deploy | All quality gates fails; deploy not run | failure; deploy skipped | PASS | Figure 7.5 |
| BP-05 | G10 (merge block) | branch protection on `main` (enforced while public) | merge prevented | merge state `BLOCKED`; required check `All quality gates` = fail | PASS (11:23-12:30 UTC) | Figure 7.7 |
| BP-06 | G10 (merge block) | repository private again (GitHub Free), 12:30:56-12:54:37 UTC | merge prevented | protection not enforced, then removed: merge state `UNSTABLE`; PR #1 made a draft | LIMITATION (temporary) | `visibility_restore.txt` |
| BP-07 | G10 (merge block) | rule re-created after the approved public change; administrator pushes PR #1's commit to a probe branch with the same rule, then tries to delete it | both rejected | push rejected (required check failing), deletion rejected; `main` protected, enforcement `everyone`; PR #1 `blocked` | PASS | `visibility_restore.txt` |

![PR 1 run](../evidence/phase07/screenshots/p07-05-pr1-run-blocked.png)

*Figure 7.5. Run 46256066435 of PR #1 (signed out): every job green except the mutation gate and "All quality gates";
the deploy job did not run.*

![PR 1 gate logs](../evidence/phase07/screenshots/p07-06-pr1-mutation-gate-fail.png)

*Figure 7.6. Saved logs of the same run: the white-box job passed (161 passed, coverage 410/410 and 268/268), and the
mutation gate failed on exactly one killable survivor, S21 at `permissions.py` L757.*

![Branch protection](../evidence/phase07/screenshots/p07-07-branch-protection.png)

*Figure 7.7. `./scripts/ci/ci_evidence.ps1 protection` (GitHub API, captured while the rule was enforced): the protection rule of `main`, PR #1 `BLOCKED`
with the failing required check, PR #10 `CLEAN` with every check passing.*

Reproduce: `git switch demo/blocked-weakened-boundary-test; ./scripts/whitebox.ps1 quick` (all pass), then
`./scripts/whitebox.ps1 mutate` and `python tests/team/mutation/mutation_gate.py` on the two sessions renamed
`validators-0.sqlite` and `permissions-0.sqlite` (gate fails on S21); the PR description lists the exact commands.

## 7. Documented fix through a pull request (PR #10, defect DC-02)

**Which fix.** The brief asks for "one documented fix through a pull request (fails before, passes after)". The
team chose a real product defect, not a test or CI defect: **DC-02** (issue [#2](https://github.com/Swagger627/SQE-Project-/issues/2),
S2), a defect in two in-scope functions (F09 `Unit.translate`, F22 `Unit.save_backend`), still present on Weblate's
`main` branch on 2026-11-29. DC-01 was not chosen: it has a workaround (PATCH) and its correct behaviour (what a full
update of a translation unit should accept) is an API design decision for upstream.

**How the pinned source stays pinned.** The fix is a reviewed patch file, `patches/weblate/0001-DC-02-keep-original-state-on-read-only-saves.patch`.
The CI job "Patched application" copies `upstream/weblate`, applies every patch in `patches/weblate/` with
`git apply` and runs the white-box tests with `SQE_APPLICATION=patched` plus Weblate's own tests of the edited code
(string editing, source strings, protected and read-only states, unit flags, the Fill read-only add-on: 685 tests).
All other gates keep measuring the unmodified release, so Phases 03-06 stay comparable. The patch keeps the file's
line count, so every line reference (inventory, coverage scope, mutation filters, call-path check) stays valid.

**The fix (one line, `weblate/trans/models/unit.py` L2644 in `Unit.save_backend`):**

```diff
-        self.original_state = self.state
+        self.original_state = self.original_state if self.state == STATE_READONLY else self.state
```

`Unit.translate()` already skips `original_state = state` for read-only saves (L3380-3383, comment: "FillReadOnlyAddon
does this"); `save_backend()` now respects the same exception instead of overwriting it.

**Regression tests** (commit 1 of the PR; they expect the fixed behaviour on the patched application and still
document the defect on the pinned release):

- `test_dc02.py::DC02ReadOnlyOriginalState::test_intended_behaviour_string_returns_to_translated` (direct calls);
- `test_dc02.py::DC02FillReadOnlyAddon::test_intended_behaviour_filled_string_returns_to_translated`: the defect
  through the real product path, the "Fill read-only strings" add-on (`FillReadOnlyAddon.daily_component`; only the
  add-on's final file commit is stubbed because the white-box fixture has no Git repository);
- `test_unit_save.py::F09Translate::test_read_only_state_original_state` (expected value follows the application).

| ID | Requirement / risk | Input / action | Expected | Actual | Verdict | Evidence |
|---|---|---|---|---|---|---|
| FX-01 | FR-04, PR-03 | pinned release, local (`./scripts/whitebox.ps1 quick -k 'DC02 or original_state'`) | defect present: observed tests pass, intended tests strict xfail | 3 passed, 2 xfailed | PASS (defect reproduced, incl. through the add-on) | `triage/dc02_pinned_local.txt` |
| FX-02 | G10 "fails before" | PR #10 commit `a62a584` (tests + job, no patch), run 46256204841 | Patched application fails on the 3 regression tests | "patches applied: 0"; 3 failed (`assert (100, 100) == (StringState.TRANSLATED, ...)`), 159 passed; all other gates passed; All quality gates failed | PASS | Figure 7.9 |
| FX-03 | G10 "passes after" | commits `f3be0e8` (patch) + `83dee55` (LF rule), run 46257445024 | all gates pass | patch applied; white-box 162 passed, 2 skipped (pinned-only tests); Weblate 685 passed, 27 skipped; every gate green; merge state `CLEAN` | PASS | Figures 7.8, 7.10, 7.7 |
| FX-04 | no regression on the pinned release | same run, the other gates | unchanged | coverage 410/410 + 268/268, 275 mutants with the 4 equivalents, SonarQube OK, API/browser/security pass | PASS | `ci/run-46257445024-pr10-after-fix/` |
| FX-05 | local reproduction | `./scripts/whitebox.ps1 patched` without / with the patch | fail / pass | 4 failed (incl. `test_call_paths`, see below) / 162 + 685 passed | PASS after correction | `triage/dc02_patched_local_*.txt` |
| FX-06 | G10, issue #2 | merge PR #10 (`ecb7e96`); `main` run 46264870491 | all gates green on `main`; issue closed | success, deploy ran; issue #2 closed with the verification comment | PASS | GitHub run, issue #2 |

![PR 10 commits](../evidence/phase07/screenshots/p07-08-pr10-commits.png)

*Figure 7.8. PR #10 commits (signed out): `a62a584` (regression tests, no fix) ✗ 17/20 checks; `f3be0e8` (the fix) ✗
0/9, its run cancelled 12 s later by the next push; `83dee55` ✓ 19/20 (the 20th is the deploy job, which runs only on
`main`).*

![PR 10 before](../evidence/phase07/screenshots/p07-09-pr10-before-fix-fail.png)

*Figure 7.9. Saved log of the "Patched application" job, run 46256204841 (before the fix): no patch applied; the three
regression tests fail with `assert (100, 100) == (STATE_TRANSLATED, ...)`.*

![PR 10 after](../evidence/phase07/screenshots/p07-10-pr10-after-fix-pass.png)

*Figure 7.10. The same job in run 46257445024 (after the fix): the patch is applied (the changed line is shown), the
regression tests pass, 162 white-box and 685 Weblate tests pass.*

Corrections made while building the fix (kept as evidence): the first local "before" run also failed
`test_call_paths.py`, because it read function locations from `upstream/` while the patched copy was imported; it now
reads the imported package (same line numbers). The add-on test first failed on the add-on's Git commit (no
repository in the fixture) and on running the add-on at installation; it now installs with `run=False` and stubs
only the commit. The patch file needed `patches/** text eol=lf` in `.gitattributes`, or Windows checkouts
(core.autocrlf=true) would turn it to CRLF and `git apply` would reject it.

**Merge.** PR #10 was merged on 2026-11-29 at 12:56 UTC with a normal merge commit, `ecb7e96`, after the owner
(Faseeh, Student 1) authorised it and stated that Mughees Hiader (Student 2) and Mazhar (Student 3) had approved
proceeding; the branch rule requires no GitHub review, and none was submitted on their behalf. The fix commit's
"Fixes #2" keyword closed issue #2 automatically at the merge; run 46264870491 on `main` then passed every gate
(including the patched application) and the verification was added to the issue. The first merge request through the
CLI timed out on GitHub's side (HTTP 504) without merging; it was repeated once through the REST API.

## 8. Repository visibility

The team's standing requirement is a **private** repository. Branch protection is not available for private
repositories on GitHub Free (API answer: "Upgrade to GitHub Pro or make this repository public to enable this
feature"). During Phase 07 the repository was made public at about 10:44 UTC on 2026-11-29 after an in-chat answer
that was read as approval; the team had not changed its standing requirement, so the change was not properly
authorised. On the team's instruction it was made **private again at 12:30:56 UTC** (about 1 h 46 min public). Just
before, GitHub reported 0 forks, 0 stars, 0 watchers and 0 views/clones (its traffic counters can lag, so this does
not prove that nobody saw it); collaborators (Swagger627 admin, MugheesHiader476 and mazhar3077 write), PRs, checks and
Actions are unchanged; branch protection is no longer enforced (section 4.4). History was not rewritten: commit
metadata (author names and e-mail addresses) and the files were visible during that window. Before it was made
public, the **whole** history had been scanned for secrets:
an exact search for the 9 real secret values in all 4,124 blobs of the 16 commits (0 hits; `local/` never committed)
and gitleaks 8.28.0 (1,108 findings, all false positives: SonarQube issue UUIDs, a file name, and public upstream test
fixtures) (`evidence/phase07/secret_scan_history.txt`). The CI logs saved as evidence were scanned for Weblate,
SonarQube and GitHub token patterns: 0 hits (runner-only secrets are masked).

**Final state.** On 2026-11-29 the repository owner (Faseeh, Student 1) explicitly approved a public repository,
replacing the earlier requirement. Before the change the whole history was scanned again (4,369 blobs of all refs:
none of the 9 local secret values, no token or cookie patterns) and personal data the evidence did not need was
redacted in the current files (the Windows account name in 3 evidence files and 1 failed-attempt screenshot, Student 1's
address in one environment record; listed in `evidence/phase07/README.md`). The repository has been **public since
12:54:37 UTC**. Still public by design or by history: commit author names and addresses (Student 1 a personal
address, Students 2 and 3 GitHub noreply addresses), Student 1's address in `scripts/switch-student.ps1` (it sets
that attribution), and the unredacted versions in earlier commits (history was not rewritten).

## 9. Defect triage

Policy: progress-log.md §4 (log only after two reproductions with evidence; severity S1-S4, priority P1-P3).
Classes used: **confirmed defect** (reproduced deviation from documented or intended behaviour), **observation**
(weakness or note without a wrong outcome), **environmental limitation**, **not a defect**. Each confirmed defect has a
GitHub issue with labels `confirmed`, `upstream`, severity, priority and category. The full table with reproduction
paths is `evidence/phase07/defects.json`.

### 9.1 Confirmed defects

| ID (issue) | Requirement / risk | Input / action | Expected | Actual | Severity / priority | Status | Evidence |
|---|---|---|---|---|---|---|---|
| DC-02 ([#2](https://github.com/Swagger627/SQE-Project-/issues/2)) | FR-04 / PR-03 | translated string → read-only flag → filled while read-only (directly or by the Fill read-only add-on) → flag removed | string returns to its earlier state (Translated) | state and original_state 100: stays read-only, cannot be edited in the editor or the API | **S2** / P2 | **Closed**: fixed by PR #10 (`ecb7e96`), verified on `main` (run 46264870491) | `test_dc02.py`, Figures 7.9-7.10 |
| DC-01 ([#3](https://github.com/Swagger627/SQE-Project-/issues/3)) | FR-01, FR-08 (API) / PR-05 | `PUT /api/units/{id}/` as translator, reviewer, admin | documented full update succeeds | 400 "labels required" without labels; 403 "Source strings properties can be set only on source strings" with labels | S3 / P3 | Won't fix here (upstream); workaround PATCH | `phase03/09_probe_put.txt`; strict xfails in every API run (CI too) |
| OBS-21 ([#4](https://github.com/Swagger627/SQE-Project-/issues/4)) | NFR-04, FR-01 / PR-11 | save while the cache (Valkey) is stopped | fails fast with an error | run 1 (Phase 06): no answer in 60 s; run 2 (2026-11-29, 300 s timeout): HTTP 500 after 198.7 s, anonymous GET 500 after 138.0 s; nothing stored | S3 / P3 | Triaged; configuration fix proposed (section 10.2) | `triage/obs21_reproduction.json`, `obs21_root_cause.txt` |
| OBS-12 ([#5](https://github.com/Swagger627/SQE-Project-/issues/5)) | FR-04 / PR-03 | `PATCH` with `state` but no `target` | 400 "Please provide both state and target..." | 400 "Number of plurals does not match..." (still refused) | S3 / P3 | Won't fix here (upstream) | `test_api_update.py::test_rule_rejections_leave_unit_unchanged` |
| OBS-09 ([#6](https://github.com/Swagger627/SQE-Project-/issues/6)) | FR-04 / PR-03 | `GET /api/schema/` | write enum lists only writable states | `StringStateEnum` [0, 10, 11, 12, 20, 30, 100], `NewUnitStateEnum` [0, 10, 11, 12, 20, 30]; 11, 12, 100 refused by the view | S4 / P3 | Won't fix here (upstream docs) | `triage/obs08_09_schema_check.txt` (2026-11-29) |
| OBS-08 ([#7](https://github.com/Swagger627/SQE-Project-/issues/7)) | FR-07 / PR-05 | `GET /api/schema/` | `q` listed for `GET .../units/` | parameters: path, `page`, `page_size` only; `q` accepted but undocumented | S4 / P3 | Won't fix here (upstream docs) | same file |
| OBS-15 ([#8](https://github.com/Swagger627/SQE-Project-/issues/8)) | FR-06 / PR-12 | save after the session expired | typed text kept or warned about | CSRF "Permission Denied" page; text lost (nothing stored) | S3 / P3 | Won't fix here (upstream usability) | `uc06.spec.js` E2, every Playwright run |
| OBS-06 ([#9](https://github.com/Swagger627/SQE-Project-/issues/9)) | FR-11 / PR-02 | translator opens an approved string | text box read-only when saving is impossible | text box editable, save buttons disabled; forced save refused (403) | S4 / P3 | Won't fix here (upstream usability) | `uc05.spec.js` main, `phase01b/ui/11` |

DC-02 was proposed as S3 in Phase 04 because it lies outside the W1/W2 flows; the triage applied the policy's
definition (S2: a wrong state with no workaround; the editor and the API both refuse to edit a read-only string),
which judges the outcome, not how often the path is used. Its priority is P2 because a fix was available.

Lifecycle (progress-log.md §4): DC-02 went Triaged, In progress (PR #10), Fixed (merged), Verified (`main` run
46264870491), **Closed**; the other seven are **Triaged** with the dispositions above. No defect was reopened. The
two reproductions per defect: DC-02 local runs on 2026-11-28 and
2026-11-29 plus CI; DC-01 Phase 03 runs 4-7 plus CI; OBS-21 Phase 06 and 2026-11-29; OBS-12 every white-box run;
OBS-08/09 Phase 02 schema export and the 2026-11-29 check; OBS-06/15 every Playwright run (Phases 05-07).

![Issues](../evidence/phase07/screenshots/p07-11-issues.png)

*Figure 7.11. The 8 issues (signed out), with severity, priority, category and `upstream` labels; issue #2 links PR #10.*

### 9.2 Items that are not confirmed defects

| ID | Classification | Reason | Status |
|---|---|---|---|
| OBS-01 | observation | F02 empty-target branch unreachable through HTTP (serializer refuses blank text first); no wrong outcome | closed |
| OBS-02 | not a defect | the response reports the stored state 11 (closed in Phase 03) | closed |
| OBS-03 | not a defect | two-level length rule by design (BR-01) | closed |
| OBS-04 | not a defect | automatic glossary component is a Weblate feature | closed |
| OBS-05 | not a defect | no client `maxlength`; the server enforces both limits, over-N text is allowed by BR-01 | closed |
| OBS-07 | environmental limitation | the test-fixture reset keeps change history | closed |
| OBS-10 | observation | lenient inputs are Django REST framework defaults; no rule outcome changes | closed, noted for the completion report |
| OBS-11 | environmental limitation | the API rate limit is a working security control | closed |
| OBS-13 | not a defect | reviewed SonarQube false positives (S2077 resolved in every CI analysis) | closed |
| OBS-14 | observation | editing clears "Needs editing" by design (usability note) | closed |
| OBS-16 | not a defect | over-N text stored as Needs rewriting by design (BR-01) | closed |
| OBS-17 | observation | CSP `style-src 'unsafe-inline'` is the upstream default needed by the templates; scripts stay blocked | accepted risk |
| OBS-18 | observation | static-file headers come from the image's nginx configuration | accepted risk |
| OBS-19 | observation | `django_language` cookie without SameSite holds only the interface language | accepted risk |
| OBS-20 | observation | msgpack CVE not reachable in this deployment | accepted risk, upgrade recommended |

## 10. Root-cause analysis

The plan asks for RCA of at least two major (S1/S2) defects. Only **one** confirmed defect is major (DC-02, S2); the
severities were not raised to reach two. The second RCA is done on OBS-21, the most consequential S3 defect (a
frozen save during an outage), and is labelled S3.

### 10.1 DC-02 (S2): read-only string keeps state 100 after the flag is removed

| Why | Answer |
|---|---|
| 1. Why does the string stay read-only? | `Unit.update_state` restores `state = original_state` when the flag is gone (L2155-2157), and `original_state` is 100. |
| 2. Why is `original_state` 100? | The add-on saved with `STATE_READONLY`; `Unit.translate` kept `original_state` on purpose (L3380-3383), but `Unit.save_backend` then set `original_state = state` (L2644). |
| 3. Why does `save_backend` overwrite it? | `original_state` is written by two methods of the same save path; the read-only exception exists only in `translate()`; `save_backend()` assigns unconditionally. |
| 4. Why was it not detected upstream? | Weblate's own add-on test (`GettextAddonTest.test_read_only`) checks only the filled text while read-only; no test removes the flag afterwards. |
| 5. Why is there no such test? | The two coupled state fields are updated in several places (update_state, translate, save_backend, batch updates) without one owner of the invariant, so the round trip read-only → editable is nobody's test target. |

- **Direct cause:** unconditional assignment in `save_backend` (L2644).
- **Root cause:** responsibility for `original_state` split between two methods with the exception in only one, and no round-trip test.
- **Corrective action:** patch 0001 (PR #10).
- **Verification:** the 3 regression tests fail without and pass with the patch (CI runs 46256204841 / 46257445024); 162 white-box and 685 Weblate tests pass on the patched application; all pinned-release gates unchanged.
- **Prevention:** round-trip tests (enter and leave read-only) for every state-writing path; one helper owning `original_state`; report upstream with the failing test.

![Fishbone DC-02](../evidence/phase07/figures/fishbone_dc02.png)

*Figure 7.12. Fishbone diagram of DC-02 (`scripts/defect_charts.py` from `evidence/phase07/defects.json`).*

### 10.2 OBS-21 (S3): a cache outage makes a save stall before HTTP 500

Measured on 2026-11-29 (`evidence/phase07/triage/obs21_root_cause.txt`): with Valkey stopped, a DNS lookup of
`cache` fails after 3-4 s; redis-py 8.1.0's default retry policy (10 retries, exponential backoff with jitter) makes
one Redis command fail only after **38.5 s**; the Weblate log of the outage holds 769 `ConnectionError ... Name or
service not known` tracebacks and 672 calls of `get_cache_version` from the 500-error reporter.

| Why | Answer |
|---|---|
| 1. Why does the save take 2-3 minutes? | Each cache access fails only after about 38 s, and the request makes several (cache reads and locks, then the error report). |
| 2. Why does one cache access take 38 s? | redis-py retries a failed connection 10 times with backoff, and each attempt waits 3-4 s for the failing DNS lookup of the stopped container. |
| 3. Why are the retries that long? | Weblate's Docker settings give the django-redis client no connect timeout or retry limit (`CACHES` OPTIONS only set the client class), so library defaults meant for short glitches apply to a full outage. |
| 4. Why does the error page add delay? | The error reporter (`trans/debug.py` `get_post_parameters`) collects versions including `get_cache_version`, which contacts the cache again and catches only `RuntimeError`, not redis `ConnectionError`. |
| 5. Why was it not noticed? | Outage handling is designed and tested for the database (fails at once); a cache outage is not part of upstream's recovery tests, and the defaults changed with newer redis-py versions. |

- **Direct cause:** every cache access retried for about 38 s during a cache outage.
- **Root cause:** library default retry policy applied without project timeouts, combined with an error reporter that depends on the failed service.
- **Corrective action (proposed, not applied to the pinned stack):** `SOCKET_CONNECT_TIMEOUT`/`SOCKET_TIMEOUT` of about 2 s and a bounded retry for the cache client; catch `ConnectionError` in `get_cache_version`. Workaround: monitor and restart Valkey; retrying the save works (NFR-04 holds, nothing is lost).
- **Verification:** rerun `tests/team/recovery/test_recovery.py` (cache case) and `reproduce_obs21.py`; the save must end within 60 s with an error and the retry must still add exactly one change.
- **Prevention:** a recovery test for every backing service; review library default changes on upgrades; a health check that alerts on a stopped cache.

![Fishbone OBS-21](../evidence/phase07/figures/fishbone_obs21.png)

*Figure 7.13. Fishbone diagram of OBS-21.*

## 11. Pareto analysis

| Category | Confirmed defects | Count | Cumulative % |
|---|---|---|---|
| API contract | DC-01, OBS-12, OBS-09, OBS-08 | 4 | 50.0 |
| UI / usability | OBS-15, OBS-06 | 2 | 75.0 |
| Business rule / state | DC-02 | 1 | 87.5 |
| Performance / recovery | OBS-21 | 1 | 100.0 |
| Permission, security | - | 0 | 100.0 |
| **Total** | | **8** | |

![Pareto](../evidence/phase07/figures/pareto.png)

*Figure 7.14. Pareto chart of the 8 confirmed defects (counts above, cumulative share below; one axis per panel).*

Interpretation: the API contract category (documentation and error-message mismatches between the published API and
its behaviour) holds half of the defects; together with UI/usability it passes 80% at the second category. No
permission or security defect was confirmed (RC-01 30/30, Phase 06). The sample is small (8 defects, 4 categories),
so the chart describes this test campaign and supports one decision only: future API work should start with a
schema/behaviour comparison. The single S2 defect lies in the rule/state category, so the Pareto ranking by count
must not be read as a ranking by risk.

## 12. GQM and monitoring (measured 2026-11-29)

| ID | Formula | Numerator | Denominator | Result | Source | Interpretation |
|---|---|---|---|---|---|---|
| GQM-01 | FULLY VERIFIED FRs ÷ 12 × 100% | 12 | 12 | **100%** | traceability.md | unchanged since Phase 06; every mandatory level ran and passed, now also in CI |
| GQM-02 | confirmed defects in the in-scope functions ÷ KLOC of the 22 functions | 3 (DC-01 in F02, DC-02 in F09/F22, OBS-12 in F02) | 0.985 KLOC | **3.05 per KLOC** | issues #2, #3, #5; source_inventory.py | first measurement with confirmed defects (was 0 before triage). All 8 confirmed defects ÷ 0.985 = 8.12 per KLOC for comparison (5 lie outside the functions: schema, UI, cache configuration) |
| GQM-03 | defects reopened ÷ defects closed × 100% | 0 | 1 (DC-02) | **0%** | GitHub issue history (#2 closed once, never reopened) | first value; one closed defect is too few to judge whether fixes hold |

Trend: GQM-01 has two measurements (0/12 until Phase 05, 12/12 after Phase 06); GQM-02 and GQM-03 have one each,
so no trend can be stated yet.

**Effort (actual vs PERT).** The effort log in `estimation.md` has no entry: actual hours of Phases 01-07 were
not recorded by the students and are **UNKNOWN**. They are not reconstructed here. E06 (CI gates, 10.67 h expected)
and E15 (defects and RCA, 7.33 h) were done in this phase without a time record. Machine time is known (about 106-120
job-minutes per CI run, section 2) but is not human effort. Assessment limitation: the actual-versus-estimate
comparison cannot be made unless the students add their own records.

## 13. Limitations

- The repository was public without proper authorisation for about 1 h 46 min (section 8), and the merge block
  was not enforced while it was private (12:30-12:54 UTC).
- Branch protection requires no human review; the "student review" of PR #10 is a process rule, not a GitHub setting.
- The SonarQube coverage condition (34%) is a floor at the measured value of whole modules; the real coverage
  requirement is the 100% gate of the 22 functions (QG-02).
- The 4 default new-code conditions of the SonarQube gate cannot fail on a first analysis (section 4.3).
- The patched application changes only DC-02; the other confirmed defects are upstream defects with a workaround
  and are reported, not fixed.
- k6, ZAP and the recovery tests are not in CI: they need a quiet machine (performance) or stop services
  (recovery) and were run on the laptop in Phase 06.
- GitHub hides job logs from signed-out visitors; the report shows the downloaded logs (`evidence/phase07/ci/*/logs/`,
  unchanged) in a terminal instead.
- Actual effort is UNKNOWN (section 12).

## 14. Conclusions

- The CI pipeline gates every PR on all tests, on 100% statement and branch coverage of the 22 business-rule functions,
  on all 275 mutants (only 4 proven equivalent survivors), on a SonarQube gate that evaluates overall code, and on
  source integrity, in about 11-14 minutes on hosted runners.
- It demonstrably fails: an innocent-looking boundary-value change passed every test and the coverage gate but was
  stopped by the mutation gate and blocked from merging (PR #1; enforcement re-tested after the final visibility change).
- A real Weblate defect (DC-02) was fixed through PR #10 with a one-line reviewed patch: its regression tests failed
  before and pass after, with 685 of Weblate's own tests and every other gate still passing; the pinned release is untouched.
- Triage confirmed 8 defects (1 S2, 4 S3, 3 S4), half of them API-contract mismatches; RCA found a split
  responsibility for `original_state` (DC-02) and unbounded cache retries (OBS-21).
