# Phase 03 evidence: API testing and automated test-data generation (2026-11-28)

All files are real command output. Every run is kept, including the failed ones.

**Redaction (security).** The final audit's secret scan found that pytest's traceback in `02_handwritten_run1.txt`
printed the test's `accounts` argument, which held synthetic tokens and passwords. The 4 leaked values in that file
were replaced with `<redacted KEY>`; nothing else in the file was changed. All affected credentials were then
rotated and checked (old values refused, new ones accepted). The fixture prints as redacted from now on. Nothing
had been committed or pushed. See `docs/environment.md` §6.

| File | Content |
|---|---|
| `00_environment.txt` | Tool versions (test image: Python 3.14.10, pytest 9.2.0, requests 2.34.2; Weblate 2026.11.2), API rate limits, upstream check, memory, free disk |
| `01_probe_api_inputs.txt` | Pre-test probe (`out/phase03/probe_api_inputs.py`): request shapes, lenient inputs, ids, pagination, `q`, T12/T14, OBS-02, change counting, enforced check off |
| `02_handwritten_run1.txt` | **Run 1** (hand-written tests only): 91 passed, 2 failed. Both were wrong test assumptions. DT-04 R1 asserted "no failing check", but the history-based 'Has been translated' check fails on that unit (OBS-07); the test now asserts the `max-length` check specifically. FR-12 expected the label "Translated", but with review on Weblate says "Waiting for review". |
| `03_all_api_run2.txt` | **Run 2**: 44 passed, 1 failed, 126 errors. HTTP 429: the admin setup account used up Weblate's default API limit of 5,000 requests per hour across the probes and runs. Fixed by a cheaper per-test restore, one-request snapshots, a bounded `Retry-After` retry, and a documented rate-limit override for the admin setup account only (environment.md §8). |
| `04_all_api_run3.txt` | **Run 3**: 160 passed, 10 failed. A generator bug: `target[0]` cases sent a stray `target[0]` key, which Weblate ignored, so the valid baseline text was saved. Fixed in `generate_cases.py`; GEN-03 now guards against it. |
| `05_all_api_run4.txt`, `05_junit_run4.xml`, `05_observations_run4.jsonl` | **Run 4**: 170 passed |
| `06_constraint_demo_diff.txt`, `constraint-demo/` | Two-constraint regeneration: demo spec, spec diff, both case files, case-by-case comparison; the original spec's hash is unchanged |
| `07_constraint_demo_run.txt` | The 7 affected demo cases run against the **unchanged** application: 5 failed and 2 passed, exactly as predicted before the run |
| `08_api_coverage.md` | Coverage inventory and metrics (generated from `12_junit_run6.xml` by `tests/team/api/coverage_report.py`) |
| `09_probe_put.txt` | DC-01 reproduction: PUT on a translation unit, 3 roles × 2 bodies |
| `10_all_api_run5.txt`, `10_junit_run5.xml`, `10_observations_run5.jsonl` | **Run 5**: **178 passed, 2 xfailed (DC-01), 0 failed, 0 skipped**; 0 throttled requests; fixture at baseline afterwards |
| `11_final_audit.txt` | Integrity audit before the credential rotation: projects, components, units, users; regeneration identical; upstream PASS. It also records the scan that found the leak described above. |
| `12_all_api_run6.txt`, `12_junit_run6.xml`, `12_observations_run6.jsonl` | **Run 6 (final, after the credential rotation)**: **178 passed, 2 xfailed (DC-01), 0 failed, 0 skipped**; 0 throttled; `08_api_coverage.md` is built from this run |
| `13_review_run7.txt`, `13_junit_run7.xml` | **Run 7 (review re-run before Student 2's sign-off)**: **178 passed, 2 xfailed (DC-01), 0 failed**; 77 generated cases executed; 0 throttled; fixture at baseline afterwards |
| `14_constraint_demo_review.txt` | Constraint demo re-run from a fresh regeneration (case file identical to `constraint-demo/cases.demo.json`): the same 5 failed and 2 passed as `07` |
| `generated_input_inventory.md` | The generator's input inventory (classes and BVA points per input) |

## Screenshots for the report (2026-11-28)

Real full-screen captures (1920×1080, `scripts/evidence-shots.ps1`): each command ran live in its own Windows
Terminal window and was captured when it finished; the images are not edited, and each has a `.txt` file holding
the same run's full output. Captions: `docs/test-design.md` §5.1.

| File | Content |
|---|---|
| `screenshots/p03-01-api-suite-run.png` / `.txt` | **Run 8** (full suite, live): 178 passed, 2 xfailed (DC-01), 0 failed, 0 errors; fixture at baseline afterwards |
| `screenshots/p03-02-generator.png` / `.txt` | Generator re-run: 77 cases; regenerated `cases.json` identical to the committed file |
| `screenshots/p03-03-constraint-demo.png` / `.txt` | Constraint demo re-run: the 7 affected cases, 5 failed and 2 passed as predicted |
| `screenshots/p03-04-dc01-put.png` / `.txt` | DC-01 tests: 2 passed, 2 xfailed |
| `screenshots/p03-05-api-coverage.png` / `.txt` | End of `08_api_coverage.md`: requirements with API evidence and run totals |
| `screenshots/failed-attempts/` | Two earlier capture attempts of shots 01-04, kept unchanged (except the Windows account name in `p03-02-generator_attempt2.png`/`.txt`, redacted on 2026-11-29; evidence/phase07/README.md). **Attempt 1:** 178 passed, 2 xfailed, then 1 error in the session teardown: the restore's repository commit exceeded the fixture's 120 s HTTP timeout (it ran beside a SonarQube analysis); shots 03 and 04 then failed at setup with HTTP 423 "Another repository operation is already in progress" while Weblate was still committing. **Attempt 2** (without SonarQube): the same pattern. Cause: Weblate writes one commit per pending change (about 1.3 s each), and a full run leaves a few hundred. Fix: the fixture's commit request now waits up to 1200 s (`scripts/sqe_fixture.py`); no test changed. Attempt 1's generator shot also showed mis-decoded ✓/✗ characters and was retaken with UTF-8 output; that one image was overwritten and is not kept. |

## How to reproduce

```powershell
./scripts/weblate.ps1 up
./scripts/weblate.ps1 seed
python tests/team/api/generate_cases.py
./scripts/weblate.ps1 test-api
python tests/team/api/coverage_report.py out/api/junit.xml out/api/coverage.md
python tests/team/api/openapi/make_constraint_demo.py out/constraint-demo
$env:SQE_CASES_FILE='out/constraint-demo/cases.demo.json'; ./scripts/weblate.ps1 test-api -PytestArgs "-k 'test_generated_case and (check- or hard- or enum-12)'"; $env:SQE_CASES_FILE=$null
```

The first command starts the stack. Regenerate the cases only after a spec change. The coverage report is
rebuilt from any JUnit file. The last command runs the affected demo cases, which are expected to fail.
