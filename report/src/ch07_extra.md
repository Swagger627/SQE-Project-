# Performance and recovery figures

## 1. k6 results against RC-03

![k6 p95 per run](../figures/k6_p95.png)

*Figure 7.3. p95 latency of `PATCH /api/units/{id}/` in the four official k6 runs, drawn from
`evidence/phase06/perf/k6_results.json` (the values in Section 7.1): every run is far below its RC-03 limit (dashed
line), with 0% unexpected failures. Throughput is shown above each bar.*

Host and container resource use (CPU, memory) was **not measured** during the k6 runs; the runs were made on an
otherwise idle laptop with the same build, machine and starting data, which is what the brief requires for
comparable runs. Resource figures are therefore not reported.

## 2. Recovery test sequence

![Recovery test sequence](../diagrams/recovery.png)

*Figure 7.4. Sequence of the automated failure-and-recovery test `tests/team/recovery/test_recovery.py` (drawn for
this report from the test code): the dependency is stopped before the save, the persisted state is checked after
the failure, the dependency is restored, the save is retried, and the final state and the change count are asserted
(exactly one change, no duplicate), up to the PO file in the repository.*
