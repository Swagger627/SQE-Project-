# Phase 06 evidence: security, performance, recovery (2026-11-28, owner Student 3)

Explained in [docs/security-testing.md](../../docs/security-testing.md) and
[docs/performance-recovery.md](../../docs/performance-recovery.md). Every file is unedited tool output, copied from
`out/` after the run. Screenshots are real 1920×1080 full-screen captures of the laptop.

| Folder / file | What it is | Run |
|---|---|---|
| `screenshots/p06-01-security-controls.png` / `.txt` | `./scripts/security.ps1 controls` live: API-SEC-01…04 and SC-01…07, **11 passed**, then the effective settings | official controls run (the `.txt` is its full output) |
| `security/junit_controls.xml`, `controls.jsonl`, `effective_settings.txt` | JUnit, observations (no credentials or cookie values), effective Django settings of that run | same run |
| `zap/zap_baseline.{html,json,md}`, `zap.yaml`, `zap_baseline_console.txt` | ZAP 2.17.0 baseline (anonymous spider + passive): FAIL 0, WARN 12, PASS 56 | `./scripts/security.ps1 zap-baseline` |
| `zap/zap_flows.{html,json,md}`, `zap_flows_console.txt`, `zap_flows_playwright_run.txt` | ZAP as passive proxy while the Playwright suite ran signed in: 47/47 passed, 1,747 requests | `./scripts/security.ps1 zap-flows` |
| `screenshots/p06-02-zap-baseline.png`, `p06-03-zap-flows.png` | The two ZAP HTML reports opened in Edge (InPrivate) | - |
| `audit/weblate_installed.txt` | The 219 Python distributions installed in the running Weblate image | `./scripts/security.ps1 audit` |
| `audit/pip_audit.{json,txt}`, `audit_console.txt`, `screenshots/p06-04-pip-audit.*` | pip-audit 2.10.0: 1 known vulnerability (msgpack 1.2.1, CVE-2026-114613) | first audit run (`audit_console.txt`) and the screenshot run (same result; the JSON/TXT files are from the screenshot run) |
| `perf/<run>_console.txt`, `<run>_summary.json`, `<run>_raw.json.gz` | k6 v2.4.0 output, summary export and every measurement (gzip of k6's JSON lines) for 1u-run1, 1u-run2, 5u-run1, 5u-run2 | `./scripts/performance.ps1 k6`; whole session in `perf/k6_all_runs.txt`, table in `perf/k6_results.json` |
| `perf/1u-trial_*` | Trial run made to check the script; its result line said FAIL because of a script bug (p95 was 73.6 ms); not part of the result | `-Runs 1u-trial` |
| `screenshots/p06-05-k6-results.png` / `.txt` | Saved console output of 5u-run2 and the table of the four official runs, shown in a terminal | display of saved files |
| `screenshots/p06-06-recovery.png` / `.txt`, `recovery/junit_recovery.xml`, `observations.jsonl` | `./scripts/performance.ps1 recovery` live: NF-REC-01 (database) and NF-REC-02 (cache), **2 passed** | official recovery run |
| `browser/desktop_run.txt`, `junit_desktop.xml` | Whole Playwright suite in Microsoft Edge on the desktop: **47 passed** (38 Phase 05 tests + FR-12 2 + security 7) | `./scripts/browser.ps1 test -Desktop` |
| `browser/screenshots/fr12/`, `security/` | Real screenshots of PW-FR12-01/02 and PW-SEC-01…07 from that run | same run |

A first start of the desktop run aborted because of a relative log path; it left the fixture off its baseline
("Welcome" in the PO file), so the fixture was reset and the run repeated. It produced no result files.
