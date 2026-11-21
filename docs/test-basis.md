# Test basis: InvenTree 1.7.3 Build Orders

`S/` = `upstream/InvenTree/src/backend/InvenTree/` and `D/` = `docs/docs/`, both at the pinned commit.
Requirements: [requirements.md](requirements.md). Rules: [business-rules.md](business-rules.md).
Traceability: [traceability.md](traceability.md).

## 1. System under test

| Item | Value |
|---|---|
| Project | InvenTree, https://github.com/inventree/InvenTree |
| License | MIT (`upstream/InvenTree/LICENSE`) |
| Version | Release `1.7.3`, commit `67229e49308256def6b01806a2ee0cd81f52a7dc` (baseline import: [upstream/BASELINE.md](../upstream/BASELINE.md)) |
| Running application | `inventree/inventree:1.7.3`, digest `sha256:bd58a1d1…dfb7`. Its 686 backend `.py` files are identical to `upstream/` (checked in Phase 04B). |
| Test data | The public demo dataset (`inventree/demo-dataset`, branch 1.7.x, commit `0959c32`) plus synthetic records created by our tests. No real data is used. |
| Module and workflows | Build Orders. W1 allocate stock; W2 complete outputs and finish ([requirements.md §1](requirements.md#1-workflows)). |

## 2. Documentation used (pinned commit)

| Document | Relevant statements |
|---|---|
| `D/manufacturing/allocate.md` | L12: completing a build removes allocated items from stock. L14-27: untracked versus tracked stock. L20: untracked stock is consumed when the build is completed. |
| `D/manufacturing/build.md` | L70-74: build status. L76-81: stock allocations. L227-246: the completion checks and overrides (Accept Incomplete, Accept Unallocated, the over-allocation choices). L255-262: cancelling; a cancelled build cannot be re-opened. |
| `D/manufacturing/bom.md` | L86-94: consumable BOM lines are not allocated to build orders. |
| `D/manufacturing/output.md` | L25-91: creating and completing outputs, Accept Incomplete Allocation, partial completion |
| API schema | Served by the running app at `/api/schema/`. It is generated from the same source, so it describes the implementation rather than independently confirming it. |

## 3. Relevant source files

`S/build/api.py` (routes L1253-1324, action views L740-1078), `S/build/serializers.py` (W1 L872-1053,
W2 L238-616 and L694-816), `S/build/models.py`, `S/build/tasks.py` (L201-400),
`S/build/status_codes.py`, `S/generic/states/transition.py`, `S/InvenTree/permissions.py`,
`S/users/ruleset.py`, `S/InvenTree/tasks.py` (`offload_task` L371-…). The exact functions are listed in
[traceability.md §3](traceability.md#3-server-side-function-inventory-pending-coverage-validation).

## 4. Existing validated behaviour

| Code | What was executed | Result | Evidence status |
|---|---|---|---|
| 02B-W1 | Allocation API on build BO0029 (demo data) | qty 0 gave 400 "Quantity must be greater than zero"; qty −1 gave 400 (field minimum); qty 318 against 317 available gave 400 "Available quantity (317) exceeded"; wrong stock item gave 400 "does not match BOM line"; viewer gave 403; valid allocation gave 201 and read-back 8/8 and 0.25/0.25 | **PRELIMINARY**: Phase 02B exploratory session (scripted API calls). Raw output not saved; must be re-run as formal tests. |
| 02B-W2 | Clean W2 run on BO0030 | issue 201 (PENDING to PRODUCTION); output completion returned a task, completed after about 2.6 s; finish 201, then COMPLETE after about 1.4 s; stock 840 to 832 and 30 to 29.75 (exactly the allocated amounts); 0 allocations left; repeated finish gave 400; cancel/hold/issue on COMPLETE gave 400 | PRELIMINARY (same) |
| 02B-R1 | Two project roles | 7 of 7 access decisions as expected ([requirements.md §3](requirements.md#3-roles-and-access-matrix)) | PRELIMINARY (same) |
| 02B-RACE | Conflicting finish/cancel/hold (BO0029, BO0031) | Inconsistent end states, see DC-01 | PRELIMINARY (same) |
| 04B-U1 | `tests/team/unit/test_build_allocation_quantity.py` | 2 passed (qty = available accepted; available + 1 rejected); `validate` 15/19 statements, 6/10 branches | **Committed**: `evidence/phase04b/06`, `07`, `09`, `10` |
| 04B-M1 | Cosmic Ray on `serializers.py` L977 | 7 of 8 mutants killed; `!=` survived | **Committed**: `evidence/phase04b/cr-*.txt` |
| 06A-API | `tests/team/api/test_w1_allocation_api.py` (API-W1-01 to 08) on the SQE fixture BO9001 | 8 passed (runs 2 and 3; run 1 had 2 failures in our own assertions, kept). Valid 201 with read-back; qty 0 and 101 rejected with records unchanged; viewer 403; repeated allocation merged into one record (12) | **Executed**: `evidence/phase06a/` (not yet committed) |
| 06B-API | `tests/team/api/test_w2_completion_api.py` (API-W2-01 to 07, R1 to R3) on the SQE fixture BO9002 | 10 passed, together with W1 (17/17 in runs 1 and 2, 18/18 in run 3). Stock 100 → 90 after finish with exactly the allocation consumed; partial 6 → 94; over-allocation trim → 90, accept → 88; invalid finishes rejected with no change; 20/20 role decisions as expected | **Executed**: `evidence/phase06b/` (not yet committed) |
| 06C-GEN | Generator `tests/team/api/generate_test_data.py` from the focused OpenAPI spec; `test_generator.py` (GEN-01 to GEN-09); `test_generated_data.py` (55 generated cases: allocate 36, finish 19) | Generator checks 11/11 passed. Generated API run 1: 52 passed, 2 failed (our Decimal(float) read-back bug), 1 xfail; run 2: **54 passed, 1 xfailed (DC-05)**. Precision probe confirmed the 0.00001 step and every quantity boundary. | **Executed**: `evidence/phase06c/` (not yet committed) |

**Still requiring formal, evidence-producing tests** (none of the PRELIMINARY items count as evidence):
1. The finish/cancel race (DC-01). Still open; Student 1's deterministic test.
2. ~~The role actions not yet verified~~: **done** in 06B (all 20 decisions automated).
3. ~~Shared stock read-back after W2~~: **done** in 06B (API-W2-01, 05, 06, 07).
4. ~~Repeated allocation (DC-03)~~: **done** in 06A (API-W1-08).
5. The consumable allocation response (DC-02). Still open (needs a consumable BOM line in the fixture).

The PRELIMINARY 02B-W1, 02B-W2 and 02B-R1 observations have been re-run as formal tests (06A-API and
06B-API), and the results agree. The rows above are kept as history.

## 5. How expected outcomes were established

1. The **upstream documentation at the pinned commit** (§2) defines intent where it exists.
2. The **pinned source code** defines the precise rule, message and boundary. Where docs and code
   agree, both are cited.
3. **Observed behaviour** (§4) only confirms that the running system matches. It is never used to
   define a requirement, so an observed defect cannot become a requirement.
4. Where neither documentation nor source settles the expected result, a **labelled assumption**
   (§6) is recorded.

## 6. Assumptions and justifications

| ID | Assumption | Justification |
|---|---|---|
| A-01 | After a finish has been accepted, the final state must be consistent: COMPLETE implies the allocated stock was consumed; CANCELLED (without `remove_allocated_stock`) implies it was not. A conflicting request should not undo this. | The docs say completion consumes stock and a cancelled build cannot be re-opened (`D/manufacturing/allocate.md` L12; `D/manufacturing/build.md` L262). The task code locks and re-checks status so that repeated requests are serialized (`S/build/tasks.py` L334-341). Concurrent conflicting requests are not documented. |
| A-02 | Allocating to a consumable line should not be reported as a successful allocation. | The docs say consumable lines "cannot be allocated" (`D/manufacturing/bom.md` L88, L94). What the API *should return* is not documented, so this is treated as an API weakness to report, not a functional requirement. |
| A-03 | Global settings stay at their defaults during testing: `BUILDORDER_REQUIRE_CLOSED_CHILDS = False` and `PREVENT_BUILD_COMPLETION_HAVING_INCOMPLETED_TESTS = False`. | Defaults are in `S/common/setting/system.py` L886-891 and L908-913. Tests that cover the setting-dependent branches (CD-07, CD-09, CD-10) set them explicitly. |
| A-04 | Unit tests run background tasks inline; API and browser tests against the stack run them on the worker and must wait for completion. | `offload_task` runs the task synchronously when no worker is running (`S/InvenTree/tasks.py` L431-449). |
| A-05 | Permissions not yet observed follow the POST-requires-build-*add* mapping. | `S/InvenTree/permissions.py` L21-25 and L255-292; consistent with the 7 observed decisions. |
| A-06 | Decimal quantities have 5 decimal places, so the BVA step is 0.00001. | `S/build/serializers.py` L925-927 (`decimal_places=5`) |
| A-07 | A build line supplied to `POST /api/build/{id}/allocate/` must belong to the build in the URL. | The view's docstring says "The BuildOrder object is specified by the URL" (`S/build/api.py` L990-999). `validate_build_line` only compares parts (`S/build/serializers.py` L889-907), so the pinned code does not enforce it (DC-05). |

## 7. Defect candidates (not requirements)

None of these is a confirmed defect yet, and no GitHub Issues have been created.

| ID | Observed behaviour | Expected behaviour or uncertainty | Evidence | Potential impact | Verification still required |
|---|---|---|---|---|---|
| DC-01 | Conflicting finish and cancel (and hold) requests are all accepted while the finish task is queued. Results: BO0029 ended COMPLETE with **no stock consumed**; BO0031 ended CANCELLED **after** consuming stock. | A-01: the final state should be consistent. Root cause in source: each task re-checks only its own target (`tasks.py` L288 checks CANCELLED; L341 checks COMPLETE), and deferred targets keep the status unchanged while queued (`transition.py` L184-201). | 02B-RACE (PRELIMINARY); source analysis (Phase 03) | Stock records contradict build status (stock overstated or understated); a status cannot be trusted | A deterministic integration test that patches `offload_task` and runs the queued tasks in both orders. **Pending.** |
| DC-02 | Allocating to a consumable line returns 201 and echoes the item, but no allocation is created. | Skipping is intended (`S/build/models.py` L1594-1596; docs `bom.md` L94); the misleading success response is uncertain (A-02). | 02B-W1 (PRELIMINARY; screw line) | The client or UI believes stock was reserved when it was not | An API test asserting the response versus the read-back; decide whether to report it as an endpoint weakness |
| DC-03 | Repeating an allocation increases the existing allocation (16 against 8 required) with 201. | **Likely intended:** allocation merges by key (`models.py` L1604-1612) and over-allocation is resolved at finish (BR-04; docs `build.md` L243-246). It is relevant to the "repeated requests, no duplicates" testing requirement: no duplicate record is created. | 02B-W1 (PRELIMINARY) | Accidental double submission over-reserves stock until finish | **Tested:** API-W1-08 (3 × 4 merged into one record of 12, no duplicate) and API-W2-06/07 (an over-allocation of 12 is rejected by default at finish, then `trim` consumes 10 and `accept` consumes 12). Behaves as documented, so this is **not a defect**. |
| DC-04 | Disallowed transitions return messages containing internal enum representations, for example `source value should be [<BuildStatus.PENDING: 10>, …], is 40`. | The rejection itself is correct (BR-03). Whether the message wording is a defect is a usability and information-disclosure question; it is not a functional failure. | 02B-W2 (PRELIMINARY); produced by django-fsm via `transition.py` | Confusing error for users; exposes internal codes | API and browser checks of the message shown to users |
| DC-05 | `POST /api/build/{BO9001}/allocate/` with the build line of BO9002 (same assembly) returns 201, and the allocation is recorded on **BO9002**. | A-07: the request should be rejected, or at least applied to the build in the URL. | Probe `evidence/phase06c/02_cross_build_line_probe.txt`; generated case `build_allocate:body:items[0].build_line:EP:invalid-line-of-another-build` is xfail(strict) in runs 1 and 2 | A client targeting one build silently changes another build's allocations (stock reservation integrity) | Triage as a defect (GitHub Issue) in the defect-management phase; confirm with a unit test of `BuildAllocationItemSerializer.validate_build_line` |

**Fixture limitation (checkpoint 06B-C).** InvenTree 1.7.3 offers no supported way to remove a COMPLETE
build (API deletion only for CANCELLED; no transition out of COMPLETE). Each API suite run therefore
leaves 5 archived SQE builds (BO95xx) with their outputs and consumed stock splits. They are isolated
from the tests and capped at 100 (`docs/environment.md` §3). This is a test-environment limitation,
not a product defect: preventing deletion of completed builds preserves stock history by design.

## 8. Test environment constraints

- **One Windows 11 laptop:**
  - about 15 GB RAM, and under 1 GB free when the app stack, Docker and a browser are all running;
  - about 10.8 GB free on C:, where Docker's disk image is stored.
  - Run memory-heavy tools (SonarQube, full mutation) one at a time.
- **App stack:** the upstream compose files with `INVENTREE_TAG=1.7.3`. After a data reset the worker
  must be restarted ([environment.md](environment.md)).
- **Unit tests:** `sqe-inventree-test:1.7.3` with an isolated SQLite test database. `--nomigrations`
  is used for speed; evidence runs apply all migrations.
- **Mutation runtime:** about 6 s per mutant with `--nomigrations`, so mutation must be filtered to
  in-scope lines.
- **CI minutes:** GitHub Actions minutes for private repositories are limited until the repository is
  made public (requires approval).

## 9. Scope

**In scope:**
- W1 and W2 (FR-01 to FR-12).
- All server-side business logic they execute: the function inventory, after call-path validation.
- Their REST operations and the matching UI screens (build detail, allocation, output completion,
  completion dialog).
- The shared records (`BuildItem`, `BuildLine`, `StockItem.quantity`, `Build.status`).
- The two roles.
- The quality attributes the assignment requires: usability and accessibility, defensive security
  (access decisions, passive scan, dependency audit), performance of one operation, and
  failure-and-recovery of a state-changing operation.
- The state transitions issue, hold and cancel, because BR-03 requires every allowed transition and
  a disallowed one from each state.

**Out of scope, with reasons:**

| Excluded | Reason |
|---|---|
| Other InvenTree modules (purchase and sales orders, part and stock management screens, reports, plugins, notifications) | Not part of W1 or W2. Stock and part internals called by W1/W2 (stock splitting, `BomItem.is_stock_item_valid`) are exercised and checked by reading back records, not unit-tested in their own modules. |
| Auto-allocation, unallocate, consume, scrap and delete outputs, external builds | Separate build actions, not steps of W1 or W2 |
| Creating parts, BOMs and build orders | Test setup only (the `Build.clean` inclusion is to be justified after call-path validation) |
| New features, production deployment, real data, email delivery | Not required by the assignment |

Out-of-scope declarations do not remove any function actually executed by W1 or W2. Each function
in the inventory is either covered or explicitly justified after the coverage-context check.
