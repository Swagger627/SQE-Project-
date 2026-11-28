# Performance and recovery testing (Phase 06, owner Student 3)

Release criterion RC-03 and gate G9 (release-criteria.md), requirements NFR-01 and NFR-04, risks PR-10 and PR-11.
The limits were fixed in Phase 02, **before** any measurement, and were not changed afterwards.

## 1. Performance test design (NF-K6-01/02)

| Item | Value |
|---|---|
| Operation | `PATCH /api/units/{id}/` with `{"target":[text],"state":20}`, the W1 save (FR-01), as the **translator** (token auth) |
| Tool | k6 v2.4.0 (`grafana/k6@sha256:3d8e5c7f…89796e`), container on the stack's network, script `tests/team/perf/k6_save_translation.js`, run by `./scripts/performance.ps1 k6` |
| Load | 1 user, and 5 users at once. Each virtual user is one editor working on its **own** string of the fixture (5 strings, so 5 users never write the same unit) and saves a **new** text every second (1 s think time). A new text every time matters: an identical save is a no-op (FR-05) and would be unrealistically fast |
| Duration | 10 s warm-up (not judged), then **60 s steady state** (judged), per run |
| Repetitions | each setup **twice** (runs 1 and 2), the fixture reset to its baseline before every run |
| Limits (RC-03) | p95 ≤ **500 ms** (1 user), p95 ≤ **1000 ms** (5 users); unexpected failures **< 1%**; any status other than 200 counts as a failure, and a check confirms that the response holds the saved text |
| Same conditions | same build (pinned images), same laptop, same starting data (fixture baseline), nothing else running against Weblate during the runs |
| Throttling | the translator keeps Weblate's default API limit (5000 requests/hour, SC-07); the four runs send about 750 requests in total, so the limit is never reached and no 429 can distort the result |

## 2. Performance results

| Run | Users | Steady requests (60 s) | Throughput | Median | p90 | **p95** | Max | Unexpected failures | Limit (p95) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1u-run1 | 1 | 57 | 0.95/s | 65.5 ms | 72.0 ms | **73.4 ms** | 74.3 ms | 0 (0%) | 500 ms | PASS |
| 1u-run2 | 1 | 57 | 0.95/s | 66.5 ms | 72.8 ms | **76.4 ms** | 80.6 ms | 0 (0%) | 500 ms | PASS |
| 5u-run1 | 5 | 279 | 4.65/s | 75.3 ms | 102.1 ms | **138.5 ms** | 407.3 ms | 0 (0%) | 1000 ms | PASS |
| 5u-run2 | 5 | 281 | 4.68/s | 68.3 ms | 96.8 ms | **112.9 ms** | 181.7 ms | 0 (0%) | 1000 ms | PASS |

All checks (status 200 and "the response holds the saved text") passed in every request of every run. Source:
`evidence/phase06/perf/` (`<run>_console.txt` is k6's own output, `<run>_summary.json` its summary export,
`<run>_raw.json.gz` every single measurement, `k6_results.json` the table above, `k6_all_runs.txt` the whole
session including the fixture resets).

**Calculation.** k6 computes p95 over all requests of the 60 s steady phase (tagged `phase:steady`; the warm-up is
excluded). For 1u-run1: 57 requests, p95 = 73.4 ms ≤ 500 ms; failure rate = 0 / 57 = 0% < 1%. For 5u-run1: 279
requests, p95 = 138.5 ms ≤ 1000 ms, 0 / 279 = 0%. Margin to the limit: 1 user ≥ 6.5×, 5 users ≥ 7.2×.

**Interpretation.**
- Five editors at once raise the median by only 2-10 ms but the tail more: p95 +40 to +60 ms and one maximum of
  407 ms (5u-run1). The five strings belong to one translation, so concurrent saves most likely wait for each other
  on the translation's lock and statistics update (F10); this was not measured separately. There is no growing
  queue: throughput follows the offered load (5 users × about 0.93 saves/s = 4.65/s), so the server is not
  saturated at 5 users.
- The two runs of each setup agree (p95 73.4 vs 76.4 ms; 138.5 vs 112.9 ms), so the result is repeatable on this
  laptop.
- **RC-03 is met**; NFR-01 holds; risk PR-10 is reduced (risk-register.md).

A trial run (`1u-trial`, made to check the script) measured p95 73.6 ms but reported "FAIL" because the result
line read a metric that k6 does not export (`http_reqs{phase:steady}`), so it counted 0 requests. The line now
counts the steady requests from `http_req_failed{phase:steady}`. The trial's files are kept in
`evidence/phase06/perf/1u-trial_*` and are not part of the result.

**Limits of the measurement.** One laptop runs Weblate, its database and k6 together, so the numbers describe this
setup, not a production server. Only the save operation of W1 is measured, at the editing pace of people (1 s think
time), not the maximum throughput.

## 3. Recovery test design (NF-REC-01/02)

NFR-04: *after a dependency failure during a save, the unit holds either the old or the new value and no duplicate
change; a retry succeeds.* `tests/team/recovery/test_recovery.py`, run on the laptop by
`./scripts/performance.ps1 recovery` (it stops and starts the stack's containers), once for each dependency of the
save path:

| Test | Dependency stopped | Why |
|---|---|---|
| NF-REC-01 | `database` (PostgreSQL 18): units, changes and pending file writes live here | the save cannot be stored |
| NF-REC-02 | `cache` (Valkey 9.1.3): Django cache, sessions, rate limits **and** the Celery broker | the save can be stored, but its follow-up tasks cannot be queued |

Steps for each: (1) *Welcome* = "Bienvenido", state 20, and the translation's change count is read; (2) the
dependency is stopped with `docker compose stop` and the translator saves "Bienvenido corregido"; (3) the
dependency is started again and the time until Weblate answers again is measured; (4) read-back: the old or the
new value, nothing else, and the change count grew by 1 only if the new value is stored; (5) the translator retries
the same save: 200, the new value, change count exactly +1 (no duplicate), and a second retry changes nothing; (6)
the pending change is written to the PO file (repository commit as admin) and the file holds the new value.

## 4. Recovery results

| Test | Dependency stopped | Save during the outage | Weblate answers again after restart | Read-back after the failure | Changes added by the failed save | Retry | After retry | Changes after retry / second retry | PO file | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| NF-REC-01 | database | **HTTP 500** `server_error` (immediately) | 1.2 s | "Bienvenido", 20 (old value) | 0 | 200 | "Bienvenido corregido", 20 | +1 / +1 (no duplicate) | "Bienvenido corregido" | PASS |
| NF-REC-02 | cache (Valkey) | **no answer** within the client's 60 s timeout | 5.2 s | "Bienvenido", 20 (old value) | 0 | 200 | "Bienvenido corregido", 20 | +1 / +1 (no duplicate) | "Bienvenido corregido" | PASS |

Run: `evidence/phase06/screenshots/p06-06-recovery.txt` (pytest, 2 passed in 113 s), JUnit
`evidence/phase06/recovery/junit_recovery.xml`, observations `recovery/observations.jsonl`. The fixture was reset to
its baseline afterwards (FIXTURE AT BASELINE).

**Interpretation.**
- In both failures the unit kept its **old** value: nothing partial, nothing half-written, no change record for the
  failed save. After the restart, one retry stored the new value with exactly one change record, a second
  identical retry added nothing (FR-05), and the PO file agrees with the database. **NFR-04 holds** for both
  dependencies; risk PR-11 is reduced.
- The two failures look different to the user. Without the database Weblate fails fast with 500. Without the cache
  the request **hangs**: the client got no answer for 60 s (the save waits on the unavailable cache or broker
  connection). Nothing was stored, so data stayed consistent, but a user sees a frozen save instead of an error.
  This is recorded as **OBS-21** (test-basis.md §4) for triage in Phase 08.

## 5. Figures

All are real 1920×1080 full-screen captures of the laptop (`evidence/phase06/screenshots/`), unedited.

![Figure 6.5](../evidence/phase06/screenshots/p06-05-k6-results.png)

*Figure 6.5. k6: the saved console output of run 5u-run2 (thresholds and the steady-phase metrics), then the table of
all four official runs.*

![Figure 6.6](../evidence/phase06/screenshots/p06-06-recovery.png)

*Figure 6.6. `./scripts/performance.ps1 recovery`: database and cache stopped during a save, both tests passed.
Full output: `p06-06-recovery.txt`.*

## 6. Conclusions

- **RC-03 met:** p95 73.4 / 76.4 ms with 1 user (limit 500) and 138.5 / 112.9 ms with 5 users (limit 1000); 0%
  unexpected failures in 674 judged requests.
- **Recovery (NFR-04) met:** after a database or cache outage during a save, the unit keeps the old value, a retry
  succeeds, and there is no duplicate change; database and file agree.
- **Gate G9 MET** (limits set first; k6 with 1 and 5 users × 2 runs; automated recovery test).
- One weakness: a cache outage makes saves hang instead of failing fast (OBS-21).
