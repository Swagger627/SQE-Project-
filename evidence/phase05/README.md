# Phase 05 evidence: use-case automation, usability and accessibility (2026-11-28)

All files are real output of the runs. Screenshots are real full-screen captures of the laptop (1920×1080,
square, no taskbar; Microsoft Edge driven by Playwright; `scripts/capture-screen.ps1`), not edited. The run-2
screenshots had rounded window corners and were retaken (see `docs/browser-testing.md` §8); runs 1-2 logs are kept. Analysis:
[docs/browser-testing.md](../../docs/browser-testing.md).

| File | Content |
|---|---|
| `02_desktop_run1_failed_uc06a2.txt` | First full desktop run: 37 passed, 1 failed. UC-06 A2 failed because of my test (the keyboard save did not reset the input check). In this run, keystrokes from the laptop's user also reached one test's text box; that screenshot was discarded and the capture guard added |
| `03_desktop_run2_final_before_fix.txt`, `03_junit_final_before_fix.xml` | **Final run on unmodified Weblate: 38 passed, 0 failed, 0 skipped** (30 use-case flows, 6 accessibility screens, 2 usability tasks); fixture at baseline afterwards |
| `08_desktop_run3_square_screenshots.txt`, `08_junit_run3.xml` | **Desktop run 3** (screenshot retake with square corners): 38 passed. Its 49 use-case and accessibility images showed an Edge "Settings and more (Alt+F)" tooltip and were not used |
| `09_desktop_a11y_after_fix_run3.txt` | **After-fix run 3b** (fix applied again, then Weblate reverted): 6 passed; axe results identical to `axe/after/`; its 6 screenshots are in `screenshots/a11y-after/` |
| `10_desktop_usability_run4_timing_fixed.txt`, `10_junit_usability_run4.xml`, `05_usability_run4.json` | **Usability run 4**: the 2 tasks with capture time excluded from time on task: 2 passed |
| `11_desktop_run5_final_screenshots.txt`, `11_junit_run5.xml` | **Desktop run 5 (final screenshots)**: 38 passed, 0 failed; axe before identical to `axe/before/`; fixture at baseline afterwards |
| `screenshots/ucNN/<flow>/` | Screenshots of every use-case flow (run 5) |
| `screenshots/usability/`, `screenshots/a11y/` | Usability tasks and accessibility screens before the fix (run 5) |
| `screenshots/a11y-after/` | Accessibility screens after the fix (run 3b) |
| `05_usability.json` | Measured task results of run 5 (steps, errors, time on task without capture time, capture time excluded, counter, stored state) |
| `05_usability_run2_includes_capture_time.json` | The run-2 measurement, whose times included the screenshot captures (superseded; kept) |
| `axe/before/`, `axe/after/` | Full axe-core JSON per screen and `summary.json`, before and after the fix |
| `lighthouse/before/`, `lighthouse/after/` | Lighthouse 13.6.0 HTML and JSON reports per screen and `summary.json` |
| `06_desktop_a11y_after_fix.txt` | Accessibility run after the fix (6 passed) |
| `07_lighthouse_after_fix.txt` | Lighthouse run after the fix. Its trailing fixture-reset error ("Weblate API not reachable") is the 429 problem fixed in `scripts/sqe_fixture.py`; the reset was then rerun (FIXTURE AT BASELINE) |

## How to reproduce

```powershell
./scripts/browser.ps1 test -Desktop                      # leave the laptop alone (about 3 minutes)
$env:SQE_A11Y_LABEL='before'; ./scripts/browser.ps1 lighthouse
docker compose -f deploy/weblate/docker-compose.yml -f deploy/weblate/docker-compose.a11y-fix.yml up -d weblate
$env:SQE_A11Y_LABEL='after'; ./scripts/browser.ps1 test -Desktop -Args 'specs/a11y.spec.js'; ./scripts/browser.ps1 lighthouse
docker compose -f deploy/weblate/docker-compose.yml up -d weblate   # back to unmodified Weblate
```
