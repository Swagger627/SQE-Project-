# Business rules: InvenTree 1.7.3 Build Orders

`S/` = `upstream/InvenTree/src/backend/InvenTree/` and `D/` = `docs/docs/`, both at commit `67229e4…`.
All rules are taken from the implementation at the pinned commit. Requirements are listed in
[requirements.md](requirements.md).

## BR-01: Allocation quantity limit (boundary rule)

| Item | Specification |
|---|---|
| Formal statement | An allocation quantity `q` for stock item `s` is accepted only if `0 < q ≤ available(s)`, where `available(s)` = `s.quantity` minus what is already allocated from `s` (build, sales and transfer allocations). |
| Inputs | `quantity` (decimal; `max_digits=15`, `decimal_places=5`); the stock item's quantity and its existing allocations |
| Preconditions | The build line and stock item exist and are valid (FR-04) |
| Conditions and outcomes | `q < 0`: rejected by the field minimum (`min_value=0`). `q = 0`: rejected, "Quantity must be greater than zero". `q > available`: rejected, "Available quantity (n) exceeded". Otherwise accepted. |
| Boundary values (3-point BVA, step 0.00001) | Lower limit: −0.00001 (reject), **0** (reject), 0.00001 (accept). Upper limit `A = available`: A − 0.00001 (accept), **A** (accept), A + 0.00001 (reject). |
| Implementation | `S/build/serializers.py` L925-927 (field), L929-934 `validate_quantity`, L966-980 (the limit in `BuildAllocationItemSerializer.validate`, using `StockItem.unallocated_quantity`, `S/stock/models.py` L1807). Model-level check `BuildItem.check_allocated_quantity`, `S/build/models.py` L2427-2488 (quantity ≤ 0; serialized stock must be exactly 1; quantity > stock; total over-allocation). Whether the API path reaches it is still to be verified, see the note below. |
| Related FRs | FR-02, FR-03 (and FR-01) |
| Techniques | Equivalence partitioning (negative / zero / valid / above available / too many decimals), 3-point BVA, statement and branch coverage, mutation (Phase 04B: the `!=` mutant on L977 survives without the A − 0.00001 case) |

## BR-02: Finishing with unallocated stock requires explicit acceptance (compound decision)

| Item | Specification |
|---|---|
| Formal statement | A finish request is rejected if the build's untracked BOM lines are not fully allocated **and** the user has not set `accept_unallocated`. |
| Real source decision | `S/build/serializers.py` **L762**, in `BuildCompleteSerializer.validate_accept_unallocated`: `if not build.are_untracked_parts_allocated and not value:` |
| Boolean operands | **A** = `not build.are_untracked_parts_allocated`, true when at least one untracked, non-consumable line has `allocated < required` (`S/build/models.py` L522-524, L1994-2026, L2293-2300). **B** = `not value`, true when `accept_unallocated` is false (the default). |
| Inputs | The allocation state produced by W1; the request field `accept_unallocated` |
| Preconditions | The build exists; the request reaches field validation. DRF runs field validators before the object-level `validate`, so this decision is evaluated even when the build is not in PRODUCTION. |
| Expected outcome | A ∧ B: 400 on `accept_unallocated`, "Required stock has not been fully allocated" (L763). Otherwise the field passes. |
| Implementation | `S/build/serializers.py` L758-765; uses `Build.are_untracked_parts_allocated`, `Build.is_fully_allocated`, `Build.unallocated_lines`, `BuildLine.is_fully_allocated` |
| Related FRs | FR-09 (W2, depends on the W1 allocations FR-01 to FR-05) |
| Techniques | Decision table, **MCC and MC/DC (selected critical decision)**, EP, API tests with and without the override. Python evaluates `and` left to right and skips B when A is false; the MCC table must record that. |

The documentation describes the override: "toggle the `Accept Unallocated` option"
(`D/manufacturing/build.md` L241).

## BR-03: Build status state machine (state-change rule)

Statuses (`S/build/status_codes.py` L19-23): PENDING (10), PRODUCTION (20), ON_HOLD (25), CANCELLED (30), COMPLETE (40).
Active statuses are PENDING, ON_HOLD and PRODUCTION (L29-33).

| Transition (endpoint) | Allowed from | To | Implementation |
|---|---|---|---|
| Issue (`issue/`) | PENDING, ON_HOLD | PRODUCTION | `S/build/models.py` L1048-1064 |
| Hold (`hold/`) | PENDING, PRODUCTION | ON_HOLD | L1072-1082 |
| Cancel (`cancel/`) | PENDING, PRODUCTION, ON_HOLD | CANCELLED (**deferred**) | L1090-1121; work done in `S/build/tasks.py` L264-320 |
| Finish (`finish/`) | Model allows PENDING, PRODUCTION, ON_HOLD, but the **API requires PRODUCTION** (`S/build/serializers.py` L795) | COMPLETE (**deferred**) | `S/build/models.py` L1004-1046; work done in `S/build/tasks.py` L324-400 |
| First output created (`create-output/`) | PENDING | PRODUCTION (automatic) | `S/build/models.py` L1246-1247 |

- **Formal statement:** a status change is permitted only from the listed source statuses. COMPLETE
  and CANCELLED are final; "a cancelled build cannot be re-opened" (`D/manufacturing/build.md` L262).
- **Rejection mechanics:** `inventree_transition` (`S/generic/states/transition.py` L22-139, using
  django-fsm) rejects a move from a status not in the source list. A request for the status the
  build already has is rejected as "…is already …" (L111-119).
- **Deferred targets:** for deferred targets, the status changes only when the background task
  finishes (`DEFERRABLE`, L142-201).
- **Inputs:** the current status and the requested action.
- **Related FRs:** FR-07, FR-08, FR-11, FR-12.
- **Techniques:** state-transition testing covering every allowed transition and at least one
  disallowed transition from each state; API tests that read the status back.
- **Disallowed examples per state:**
  - PENDING: finish (400 by API rule).
  - PRODUCTION: issue.
  - ON_HOLD: hold.
  - COMPLETE: issue, hold or cancel.
  - CANCELLED: issue.

## BR-04: Over-allocated stock at completion

| Item | Specification |
|---|---|
| Formal statement | If any build line is over-allocated (`allocated > required`), a finish request is rejected when `accept_overallocated = reject` (the default). With `trim`, the excess is deallocated before consumption. With `accept`, the whole allocated quantity is consumed. |
| Real source decision | `S/build/serializers.py` **L744**: `if build.is_overallocated() and value == OverallocationChoice.REJECT:`. Then `save()` passes `trim_allocated_stock = (choice == TRIM)` (L810-815), and the task trims before consuming (`S/build/tasks.py` L350-354). |
| Conditions | C1 = the build is over-allocated (`S/build/models.py` L2058-2076, using `BuildLine.is_overallocated` L2302-2306). C2 = the choice (`reject`, `accept` or `trim`; L694-705). |
| Expected outcome | C1 and reject: 400 "Some stock items have been overallocated". C1 and trim: only the required quantity is consumed. C1 and accept: the allocated quantity is consumed. Not C1: the choice has no effect. |
| Implementation | `S/build/serializers.py` L740-747, L803-816; `S/build/models.py` L1278-1328 (`trim_allocated_stock`), L674-977 (`complete_allocations`) |
| Related FRs | FR-10, FR-11; related allocation rule FR-05 (tracked/untracked output) |
| Techniques | Decision table (2 × 3), stock read-back after finish, MC/DC on L744 |

Over-allocation is **permitted during allocation** (W1 only checks the stock item's availability,
BR-01) and is resolved at completion; the upstream docs describe exactly this
(`D/manufacturing/build.md` L243-246). This is why repeated allocation above the requirement is a
defect *candidate*, not an assumed defect (DC-03).

## Compound decisions for MCC and MC/DC (critical module)

These are real source-level decisions with two or more Boolean operands on the W1/W2 paths. No
operands have been combined across functions. Tables are produced in a later phase.

| ID | Location (`S/build/…`) | Decision | Rule / FR | On API path? |
|---|---|---|---|---|
| **CD-01** | `serializers.py` L762 | `not build.are_untracked_parts_allocated and not value` | **BR-02** / FR-09 | Yes (finish) |
| CD-02 | `serializers.py` L959-960 | `stock_item.part_id != build_line.bom_item.sub_part_id and (not build_line.bom_item.is_stock_item_valid(stock_item))` | FR-04 | Yes (400 seen, PRELIMINARY 02B-W1) |
| CD-03 | `serializers.py` L744 | `build.is_overallocated() and value == OverallocationChoice.REJECT` | BR-04 / FR-10 | Yes (400 seen, PRELIMINARY 02B-W2) |
| CD-04 | `serializers.py` L780 | `build.remaining > 0 and not value` | FR-09 | Yes (400 seen, PRELIMINARY 02B-W2) |
| CD-05 | `serializers.py` L983 | `output is None and build_line.bom_item.sub_part.trackable` | FR-05 | Yes |
| CD-06 | `serializers.py` L991 | `output is not None and not build_line.bom_item.sub_part.trackable` | FR-05 | Yes |
| CD-07 | `serializers.py` L789-791 | `get_global_setting('BUILDORDER_REQUIRE_CLOSED_CHILDS') and build.has_open_child_builds` | FR-08 | Yes (setting-dependent) |
| CD-08 | `serializers.py` L584 | `location and location.structural` | FR-07 | Yes |
| CD-09 | `models.py` L1439 | `prevent_incomplete and not output.passedAllRequiredTests(…)` | FR-07 | Yes (setting-dependent) |
| CD-10 | `models.py` L1025-1028 | `get_global_setting('BUILDORDER_REQUIRE_CLOSED_CHILDS') and self.has_open_child_builds` | FR-11 | Yes (inside `complete_build`) |
| CD-11 | `models.py` L656-658 | Same setting-and-child-builds condition in `can_complete` | FR-08 | To verify |
| CD-12 | `models.py` L2354-2357 | `stock_item.part and stock_item.part.trackable and not self.install_into` (3 operands) | FR-05 | To verify (see note) |

**Note on API paths.** `Build.allocate_stock` writes allocations with `bulk_create` and in-place
quantity updates (`S/build/models.py` L1604-1660), which bypass `BuildItem.save()`/`clean()`.
Whether `BuildItem.clean` and `check_allocated_quantity` (CD-12, BR-01 model check) run on the W1 API
path must be confirmed with coverage contexts before they are counted as W1 business logic.

## White-box coverage needs

All functions in the inventory in [traceability.md](traceability.md#3-server-side-function-inventory-pending-coverage-validation)
need statement and branch coverage once their call path is confirmed. Rule-critical branches:
- BR-01: L931, L977, plus the bulk-context branch L969-975.
- BR-02 and the sibling override checks: L744, L762, L780.
- The tracked/untracked output checks: L983, L991.
- The finish preconditions: L789-799.
- The deferred-transition and task re-check branches: `tasks.py` L341-347, L288-293.
- Consumption: `complete_allocations` (L674-977, complexity about 33), including its idempotency
  snapshot branch.
