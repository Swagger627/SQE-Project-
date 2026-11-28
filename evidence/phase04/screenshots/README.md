# Phase 04 screenshots (report evidence, 2026-11-28)

Real full-screen captures of the laptop (1920×1080, taken by `scripts/evidence-shots.ps1` with
`scripts/capture-screen.ps1`). Each command ran live in its own Windows Terminal window, and each page was opened in
a Microsoft Edge InPrivate window (no account, sync or extensions). The capture is refused unless that window is in
front. The images are not edited. Every terminal shot has a `.txt` file holding the same run's full output.

| File | What it shows | Used in |
|---|---|---|
| `p04-01-whitebox-run.png` / `.txt` | `./scripts/whitebox.ps1 test`: the white-box suite with coverage, run again for the report: 161 passed, 1 xfailed (DC-02); 22 in-scope functions 410/410 statements and 268/268 branches | white-box-testing.md Figure 3.1 |
| `p04-02-mcdc-run.png` / `.txt` | `./scripts/whitebox.ps1 quick -PytestArgs '-k mcdc -rA'`: every MCC/MC/DC test by name, 14 passed | Figure 5.1 |
| `p04-03-coverage-html.png` | coverage.py HTML report of the final run (`../09_coverage_html/index.html`) | Figure 3.2 |
| `p04-04-cfg-f15.png` | The CFG of F15 (`docs/img/cfg-f15.svg`) opened full screen | section 4 (Figure 4.1 shows the SVG itself) |
| `p04-05-mutation-final.png` / `.txt` | `tests/team/mutation/final_score.ps1`: final mutation score computed from the saved run-1 and run-3 summaries | Figure 7.1 |
| `p04-06-sonar-overview.png` | SonarQube project summary (overall code) after the report re-analysis | Figure 6.1 |
| `p04-07-sonar-issues.png` | All open issues of `sqe-weblate`: the 2 false positives S3516 and S2077 | Figure 6.2 |
| `p04-08-sonar-gate.png` | The default gate "Sonar way" and its four new-code conditions | Figure 6.3 |
| `p04-09-sonar-f15-complexity.png` | `sqe-weblate-complexity`: SonarQube's complexity of F15 (L98) = 7 | Figure 6.4 |

`../sonar_evidence/` holds the two report re-analyses: run 1 also scanned the git-ignored
`tests/team/browser/node_modules/` (24 extra issues in a third-party locale file; its overview screenshot was not
used), and run 2 excludes `node_modules` and gives the same 2 open issues as the final analysis (`run2_api_check.txt`).
Its printed summary line `issues: 26` also counts the 24 issues that run 2 closed.
