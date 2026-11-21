# Phase 06C evidence: OpenAPI spec and EP/BVA test-data generation (Student 2), 2026-11-21

Real execution output copied from `out/phase06c/` (ignored by Git). Line endings, BOMs and terminal colour
codes were normalised; nothing else was changed. No credentials are recorded. Explanatory material
(not execution output) is limited to the "Differences" note at the end of `00` and this README.

| File | Kind | What it shows |
|---|---|---|
| `00_schema_inspection.txt` | Executed + note | Live `/api/schema/` of the pinned app (OpenAPI 3.0.3, API 570, 292 paths, SHA-256 recorded; full file not committed): the 11 W1/W2 operations, their fields and documented responses, and 4 differences from the implementation |
| `01_precision_probe.txt` | Executed | Allocate quantity behaviour on the fixture: 0.000001 → 400 (5 decimal places), 0.00001 → 201, 0 → 400, −0.00001 → 400, 99.99999 → 201, 100 → 201, 100.00001 → 400, 12345678901 → 400, "abc" → 400, null → 400. Confirms the step 0.00001 and both boundaries. |
| `02_cross_build_line_probe.txt` | Executed | **DC-05**: allocate on BO9001 with BO9002's build line → 201; the allocation is recorded on BO9002; restore cleaned it |
| `03_seed_with_unrelated.txt` | Executed | Seed adds part SQE-CMP-099 with stock SQE-X = 10; run twice: 3 SQE parts, 1 SQE-X item, not in any BOM |
| `04_generator_tests.txt`, `junit_generator.xml` | Executed | Generator checks GEN-01 to GEN-09 (11 test items): **11 passed** |
| `input_inventory.md` | Generated | Input inventory produced by the generator from the spec (35 inputs) |
| `05_generated_api_run1.txt`, `junit_generated_run1.xml`, `observations_generated_run1.jsonl` | Executed | Generated API run 1: **52 passed, 2 failed, 1 xfailed**. Both failures were in our test code: `Decimal(float)` in the read-back turned 0.00001 and 99.99999 into binary approximations; the app stored the exact values. Kept unedited. |
| `06_generated_api_run2.txt`, `junit_generated_run2.xml`, `observations_generated_run2.jsonl` | Executed | After the fix (`Decimal(str(...))`): **54 passed, 1 xfailed (DC-05, strict)** |
| `constraint-demo/` | Executed | Demo spec (C1 `multipleOf` 0.00001 → 0.01; C2 quantity > 0 → ≥ 1), original and demo test data, `diff.txt` (11 changed quantity cases; `lower-at` changes from invalid to valid), and `api_run_with_demo_data.txt`: quantity cases from the demo data against the unchanged app give **12 passed, 2 failed**, exactly the predicted `lower-below` 0.99 and `too-many-decimal-places` 50.501 |
| `07_full_regression.txt`, `junit_full_regression.xml` | Executed | `./scripts/run_api_tests.ps1 test`: 18 W1/W2 + 11 generator + 55 generated = **83 passed, 1 xfailed, 0 failed** (553 s; JUnit 84 tests, 0 failures, 0 errors, 1 skipped = the xfail) |
| `08_restore_after_regression.txt` | Executed | Restore and `FIXTURE AT BASELINE`; archived builds 27 → **32** (the 5 completions of the W2 suite; the generated tests add none); 28 demo builds untouched |
| `09_versions_resources.txt` | Executed | InvenTree 1.7.3 (API 570), Python versions, pytest 9.1.1, requests 2.34.2, container memory, host RAM and disk |
| `10_audit_06cc.txt`, `audit_06cc.py` | Executed | Checkpoint 06C-C audit from the committed files: 184 unique cases (154 EP, 30 BVA); 55 executed case ids equal the generator ids; 129 PENDING (per operation); regression 84 tests = 83 passed + 1 xfail (DC-05, strict, still asserting 400 + no change); demo 2 failed / 12 passed; historical failures preserved. **PASS.** |
| `10a_audit_06cc_first_run_script_bug.txt` | Executed | First audit run: one FAIL caused by our audit script (allocate and finish share path-id suffixes, so a set merged 3 pairs: 52 instead of 55). Kept unedited; fixed by keying on (test function, case). |

The generator output used by the tests is committed at `tests/team/api/generated/test_data.json`
(184 cases). GEN-09 checks that it matches the spec.
