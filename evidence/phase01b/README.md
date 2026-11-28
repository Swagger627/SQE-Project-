# Phase 01B evidence: Weblate environment and workflows (2026-11-28)

All files are real command output. Credentials, tokens and cookies never appear. Failed or superseded runs
are kept.

| File | Content |
|---|---|
| `01_git_env.txt` | Git state (HEAD `51ccf26` = `origin/main`, private, PDF blob unchanged), free space, RAM, Docker version, Docker disk location (C:, unchanged) |
| `02_upstream_verify.txt` | `verify_upstream.py --online`: PASS, 2,693/2,693 files; tamper self-test FAIL then PASS |
| `03_docker_up.txt` | First `up` failed in the wrapper (PowerShell treated Docker's stderr as an error); `up` after the fix: healthy in 45 s |
| `04_services.txt` | Services, images and digests, runtime versions; **all 936 Python files of the image's `weblate` package are identical to the pinned commit** |
| `05_seed_run1.txt`, `06_seed_run2.txt` | First seed (creates everything), then the second seed ("nothing to change"), with record counts: 1 project, 1 SQE component plus Weblate's automatic glossary, `en` + `es`, 5 units, 2 SQE users |
| `07_api_probe_run1.txt` | First API probe. Accents garbled by the console encoding, full 1,200-character values printed, and one probe text of 22 characters, which exceeds `max-length:20` (see BR-01). Kept. |
| `07_api_probe_run2.txt` | Rerun with abbreviated long values and a short reviewer text. Accents in Latin-1, because `-I` ignores `PYTHONIOENCODING`. |
| `07_api_probe_run3.txt` | **Reference run** (UTF-8). Same status codes and states as run 2. W1, W2, the W2 alternative, BR-01 to BR-04, read-back after every request. |
| `08_reset_check.txt` | Fixture dirtied in 6 ways → verify FAIL → reset repairs it → second reset "nothing to change" → verify PASS |
| `09_reset_check_run2.txt` | After adding the file-consistency step: pending changes committed to the PO file; verify now also checks the downloaded PO file |
| `10_role_probe.txt` | The remaining role-matrix decisions (anonymous 401, reviewer translates, translator delete/settings 403) |
| `probes/` | The probe scripts that produced `07`, `08`/`09` and `10` |
| `screenshots/p01-01-stack-health.png` / `.txt` | Full-screen capture (2026-11-28, report evidence): stack health with image digests, API 200, pinned baseline (environment.md Figure 2.1) |
| `screenshots/p01-02-upstream-online.png` / `.txt` | `verify_upstream.py --online`: 2,693/2,693 files, manifest matches GitHub, PASS (Figure 2.2) |
| `screenshots/p01-03-fixture-seed-reset.png` / `.txt` | Seed "nothing to change", then reset and verify: FIXTURE AT BASELINE (Figure 4.1) |

Note on `11_final_checks.txt`: the first version of its final scan used a label containing the tool names it
searched for, so the scan matched its own label. Those two lines were removed and the scan was rerun with a
neutral label (the lines from "tool-name scan" onwards). The remaining matches are only the file name
`docs/ai-use-log.md`.

## Results summary (API)

| Check | Result |
|---|---|
| W1: translator saves "Bienvenido" on *Welcome* | 200; read-back state 20, text "Bienvenido"; an identical repeat gives 200 with no change and no new unit |
| W2: reviewer approves | 200; read-back state 30. The translator's approval attempt before it was refused (400) with no change. |
| W2 alternative: send back | Reviewer sets *Cancel* to state 10 (200). The translator fixes it to state 20 (200). |
| BR-01 boundaries (N = 20, hard limit 1200) | Lengths 19 and 20 give state 20; 21 gives state 11; 1199 and 1200 give state 11; 1201 gives 400 "Translation text too long!" with no change |
| BR-02 A×B | All 4 combinations as expected (only T,T approves) |
| BR-03 | Translator: 403 on text change and on state-only change. Reviewer: may edit, keep approved, or un-approve. |
| BR-04 | 10 text/state combinations as expected (see `docs/test-basis.md`) |
| Reset | 2 runs, each repaired and verified; idempotent |

## UI verification

The first pass of this phase ended without UI checks, because signing in was left open. The UI checks were
then done in a second pass (`ui/`, 11 screenshots with an API read-back after each action):
- W1, both length limits, W2 approve and send back, and the Translator restriction on approved strings are
  **verified**;
- the UI matches the API in every case.

See `ui/README.md`.
