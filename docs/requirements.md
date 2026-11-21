# Requirements: InvenTree 1.7.3 Build Orders (W1, W2)

Source references use the path `S/` = `upstream/InvenTree/src/backend/InvenTree/` at commit
`67229e49308256def6b01806a2ee0cd81f52a7dc`, and `D/` = `docs/docs/` of the same upstream commit
(cited, not imported). Evidence codes are explained in [test-basis.md](test-basis.md#4-existing-validated-behaviour).
Business rules are defined in [business-rules.md](business-rules.md).

## 1. Workflows

| | **W1: Allocate stock to a build order** | **W2: Complete build outputs and finish the build order** |
|---|---|---|
| Business objective | Reserve specific component stock for a planned build, so the build's material is accounted for before production | Record finished product units and close the build, consuming the reserved component stock |
| Actors | Production Manager (performs); Production Viewer (may only view) | Same |
| Starting condition | A build order exists for an assembly that has a bill of materials (BOM); component stock items exist | W1 has allocated the required (untracked) stock; the build has the required quantity of outputs |
| Preconditions | Build is active (PENDING, PRODUCTION or ON_HOLD); the BOM line is not consumable; the stock item is in stock; the user has build *add* permission | Build is in PRODUCTION (issued); outputs exist and are *in production*; the user has build *add* permission |
| Trigger | User selects stock for a build line and confirms the allocation | User completes the outputs, then chooses *Complete Build Order* |
| User actions | 1. Choose a build line. 2. Choose a stock item. 3. Enter a quantity (and an output for tracked parts). 4. Submit. | 1. (Issue the build if PENDING.) 2. Create an output. 3. Complete the output to a location. 4. Finish the build, choosing the override options where needed. |
| API endpoints (`S/build/api.py`) | `POST /api/build/{id}/allocate/` (L1280, view L990); read back with `GET /api/build/line/?build={id}` and `GET /api/build/item/?build={id}` | `POST /api/build/{id}/issue/` (L1307), `create-output/` (L1293), `complete/` (L1288, view L852), `finish/` (L1309, view L928); `hold/` (L1308) and `cancel/` (L1310) for state-transition tests |
| Inputs | `items[]`: `build_line` (id), `stock_item` (id), `quantity` (decimal, 5 dp), `output` (id, optional) | `complete/`: `outputs[]` (`output`, optional `quantity`), `location`, `status_custom_key`, `accept_incomplete_allocation`, `notes`; `finish/`: `accept_overallocated` (`reject`/`accept`/`trim`), `accept_unallocated` (bool), `accept_incomplete` (bool) |
| Expected outcome | HTTP 201. An allocation (`BuildItem`) exists for (line, stock item, output) and the line's allocated quantity rises by `quantity` | `complete/` returns a background-task reference; the output becomes an in-stock item and the build's *completed* count rises. `finish/` returns 201 and the build becomes COMPLETE |
| Postconditions | Stock quantity is unchanged (stock is reserved, not consumed); an existing allocation for the same key is increased, not duplicated (`S/build/models.py` L1604-1612) | Untracked allocated stock is subtracted from the stock items; allocations are deleted; status is COMPLETE, with completion date and user set |
| Shared records read | `Build` (status, part), `BuildLine` (BOM item, required quantity), `StockItem` (quantity, existing allocations) | `BuildItem` allocations, `BuildLine` allocated quantities, `StockItem` quantities, `Build` status/remaining/outputs |
| Shared records changed | **`BuildItem`** (created or increased) | **`BuildItem`** (consumed or trimmed, then deleted), **`StockItem.quantity`** (reduced), `Build` (status, completed), output `StockItem` |
| Failure outcomes | HTTP 400 with a field message (quantity, stock item, output); HTTP 403 for users without permission | HTTP 400 (wrong state, incomplete outputs, unallocated, over-allocated or incomplete without override); HTTP 403 without permission |
| Backend functions | `BuildAllocationItemSerializer.validate*` (`S/build/serializers.py` L889-998), `BuildAllocationSerializer` (L1036-1053), `Build.allocate_stock` (`S/build/models.py` L1547-1661) | `BuildOutputSerializer.validate_output` (L257-290), `BuildOutputComplete.post` (`api.py` L859-891), `tasks.complete_build_outputs` (`S/build/tasks.py` L201-260), `Build.complete_build_output` (models L1472-1544), `BuildCompleteSerializer` (L740-816), `Build.complete_build` (L1004-1046), `tasks.complete_build` (L324-400), `Build.complete_allocations` (L674-977) |

### Shared-data dependency

The shared record is the build's **stock allocation (`BuildItem`)**, together with the
`StockItem.quantity` it refers to.
- W1 **creates or increases** allocations.
- W2 **reads** them to decide whether the build may be finished:
  - BR-02: are untracked parts fully allocated?
  - BR-04: are any lines over-allocated?
- W2 then **consumes** them, reducing `StockItem.quantity` by the allocated amounts and deleting the
  allocation records.

The upstream docs state that untracked stock is consumed when the build is completed
(`D/manufacturing/allocate.md` L12, L20). So the stock quantity after W2 depends directly on what W1
allocated.

### Asynchronous behaviour in W2

- **Output completion.** `complete/` hands the work to the background worker and returns a task
  reference (`api.py` L859-891). The output is completed later by `tasks.complete_build_outputs`.
- **Finish and cancel.** `complete_build` and `cancel_build` use a deferred target state
  (`DEFERRABLE`, `S/generic/states/transition.py` L142-201). While the background task is queued,
  the status stays unchanged; the status change, stock consumption and allocation deletion happen in
  `tasks.complete_build` (L324-400) and `tasks.cancel_build` (L264-320).
- **When the work runs inline.** If no worker is running (for example in unit tests), the task runs
  immediately, inside the request.

Tests must therefore wait for, or control, these tasks before checking postconditions.

> **Expected behaviour versus observed defects.** The requirements below describe intended behaviour
> established from source and documentation. Behaviour that may deviate from it is recorded separately
> as defect candidates DC-01 to DC-04 in [test-basis.md](test-basis.md#7-defect-candidates-not-requirements).

## 2. Functional requirements

Priority: H = high, M = medium. Verification: U = unit (white-box), A = API/integration,
E = browser end-to-end (Playwright).

| ID | WF | Requirement | Source reference | Expected behaviour | Pri | BR | Verify |
|---|---|---|---|---|---|---|---|
| FR-01 | W1 | A valid allocation request shall create an allocation for (build line, stock item, output). If one already exists for that key, its quantity shall be increased instead of creating a duplicate. | `S/build/models.py` L1588-1612, L1660 | 201. The line's `allocated` rises by the requested quantity. There is exactly one `BuildItem` per key. Stock quantity is unchanged. | H | BR-01 | U, A, E |
| FR-02 | W1 | The allocation quantity shall be greater than zero. | `S/build/serializers.py` L926-934 | 0 is rejected with "Quantity must be greater than zero". Negative values are rejected by the field minimum (0). | H | BR-01 | U, A |
| FR-03 | W1 | The allocation quantity shall not exceed the stock item's quantity not already allocated. | `S/build/serializers.py` L966-980 | Quantity = available is accepted. Quantity > available gives 400 "Available quantity (n) exceeded". | H | BR-01 | U, A, E |
| FR-04 | W1 | The stock item shall be in stock, and shall either be the BOM line's sub-part or be a valid substitute or variant of it. | `S/build/serializers.py` L918-923, L959-964; `S/part/models.py` L3025 | An out-of-stock item is rejected ("Item must be in stock"). A non-matching item is rejected ("Selected stock item does not match BOM line"). | H | - (CD-02)* | U, A |
| FR-05 | W1 | Allocation of a tracked (trackable) sub-part shall name a build output; allocation of an untracked sub-part shall not. | `S/build/serializers.py` L983-997; `D/manufacturing/allocate.md` L14-27 | A missing output for a tracked part, or an output given for an untracked part, gives 400. | M | BR-04† | U, A |
| FR-06 | W1 | Only users whose role grants build *add* permission shall allocate stock. | `S/InvenTree/permissions.py` L21-25, L210-292; `S/users/ruleset.py` L119-126; `S/InvenTree/settings.py` L572-575 | Production Manager gets 201; Production Viewer gets 403. | H | - | A, E |
| FR-07 | W2 | Completing an output shall only accept outputs that belong to the build and are still in production. The completed output shall become an in-stock item at the given location, and the build's completed quantity shall increase. | `S/build/serializers.py` L257-290, L584-616; `S/build/models.py` L1407-1544; `S/build/tasks.py` L201-260 | An output already completed or from another build is rejected. After the background task finishes, the output is in stock (`is_building = false`) and `completed` has increased. | H | BR-03 | U, A, E |
| FR-08 | W2 | Finishing shall be rejected unless the build is in PRODUCTION and has no incomplete outputs. | `S/build/serializers.py` L795-799; `D/manufacturing/build.md` L227-231 | 400 "Build order must be in production state" or "Build order has incomplete outputs". | H | BR-03 | U, A |
| FR-09 | W2 | Finishing a build whose untracked parts are not fully allocated, or whose required quantity is not completed, shall be rejected unless the corresponding override (`accept_unallocated`, `accept_incomplete`) is true. | `S/build/serializers.py` L758-783; `D/manufacturing/build.md` L231-241 | Without the override: 400 on `accept_unallocated` or `accept_incomplete`. With the override: finishing proceeds. | H | BR-02 | U, A, E |
| FR-10 | W2 | Finishing a build with over-allocated stock shall be rejected when `accept_overallocated` is `reject` (the default). With `trim` the excess shall be deallocated before consumption; with `accept` the full allocated amount shall be consumed. | `S/build/serializers.py` L740-747, L803-816; `S/build/models.py` L1278-1328; `D/manufacturing/build.md` L243-246 | `reject` gives 400 "Some stock items have been overallocated". `trim` consumes only the required amount. `accept` consumes the allocated amount. | H | BR-04 | U, A |
| FR-11 | W2 | A successful finish shall set the status to COMPLETE, subtract each untracked allocation's quantity from its stock item, and delete the build's allocations. Repeating the request shall not consume stock again. | `S/build/tasks.py` L324-400; `S/build/models.py` L674-977, L1004-1046; `D/manufacturing/allocate.md` L12, L20 | Status 40 (COMPLETE). Stock is reduced by exactly the allocated amounts. 0 allocations remain. A repeated finish gives 400. | H | BR-03 | U, A |
| FR-12 | W2 | Status changes shall follow the build state machine (BR-03). Transitions out of COMPLETE or CANCELLED shall be rejected, and only users with build *add* permission may trigger transitions. | `S/build/models.py` L1004-1123, L1246-1247; `S/build/status_codes.py` L19-33; `D/manufacturing/build.md` L262 | Allowed transitions return 201. Disallowed ones return 400 "Invalid transition…". Viewer gets 403. | H | BR-03 | U, A, E |

\* FR-04 is not one of the four selected business rules, but it contains the real compound decision CD-02 (listed in business-rules.md for MC/DC).
† FR-05 is listed under BR-04 as a related allocation rule; BR-04's primary subject is over-allocation (FR-10).

**Count:** W1 has 6 (FR-01 to FR-06) and W2 has 6 (FR-07 to FR-12). The assignment requires at
least 8 in total and at least 3 per workflow.

## 3. Roles and access matrix

The two test roles are InvenTree groups created by the seed script `tests/team/api/sqe_fixture.py` (Phase 06A, not yet committed; `./scripts/run_api_tests.ps1 seed`), which is safe to repeat. They are not part of the demo data and must be re-seeded after a full reset.

| Role | Build ruleset | Stock, part, stock-location rulesets |
|---|---|---|
| **SQE Production Manager** | view, add, change (no delete) | view |
| **SQE Production Viewer** | view | view |

**How permissions are applied:**
- REST requests are checked by `ModelPermission` (Django model permissions) and by `RolePermission`
  (`S/InvenTree/settings.py` L572-575).
- `RolePermission` maps GET→view, POST→add, PUT/PATCH→change, DELETE→delete
  (`S/InvenTree/permissions.py` L21-25).
- The build action endpoints are POST requests whose queryset model is `Build` (for example `api.py`
  L928-933), so they require build **add**, not *change*.

| Action (endpoint) | Manager expected | Viewer expected | Evidence (automated API tests; all observed = expected) |
|---|---|---|---|
| View build (`GET /api/build/{id}/`) | 200 | 200 | Manager 200 (API-W1-01); viewer 200 (API-W1-02) |
| Create build, test setup only (`POST /api/build/`) | 201 | 403 | Manager 201 (API-W2-R3, record removed again); viewer 403 and nothing created (API-W2-R1) |
| Allocate stock (`POST …/allocate/`) | 201 | 403 | Manager 201 (API-W1-04); viewer 403, records unchanged (API-W1-03) |
| Issue build (`POST …/issue/`) | 201 | 403 | Manager 201 (API-W2-01); viewer 403 (API-W2-R1) |
| Create output, W2 setup step (`POST …/create-output/`) | 201 | 403 | Manager 201 (API-W2-01); viewer 403 (API-W2-R1) |
| Complete output (`POST …/complete/`) | 200 (queued task) | 403 | Manager 200, output completed after polling (API-W2-01); viewer 403 (API-W2-R1) |
| Finish build (`POST …/finish/`) | 201 | 403 | Manager 201, COMPLETE after polling (API-W2-01); viewer 403 (API-W2-R1) |
| Hold build (`POST …/hold/`) | 201 | 403 | Manager 201, status ON_HOLD (API-W2-R2); viewer 403 (API-W2-R1) |
| Cancel build (`POST …/cancel/`) | 201 | 403 | Manager 201, then CANCELLED (API-W2-R2); viewer 403 (API-W2-R1) |
| Delete build (`DELETE /api/build/{id}/`) | 403 (no delete permission) | 403 | Manager 403 and viewer 403 on a CANCELLED build, which still exists (API-W2-R2); viewer 403 on an active build (API-W2-R1) |

All 20 decisions (10 actions × 2 roles) were confirmed by automated API tests in Phases 06A and 06B
(`evidence/phase06a/`, `evidence/phase06b/`). The source-derived expectation (POST requires build
*add*; DELETE requires build *delete*) held for every endpoint, so no correction was needed. The
browser-level access checks (Student 3) are still to be done.
