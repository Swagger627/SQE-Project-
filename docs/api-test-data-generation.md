# API test-data generation (OpenAPI → EP / 3-point BVA → pytest)

Owner: Student 2 (Mughees Hiader). Phase 06C. Evidence: [evidence/phase06c/](../evidence/phase06c/).

## 1. Focused OpenAPI specification

[`tests/team/api/openapi/sqe-build-api.json`](../tests/team/api/openapi/sqe-build-api.json) is a valid OpenAPI 3.0.3
document covering only the W1/W2 endpoints of InvenTree 1.7.3 (API version 570, commit `67229e4`):

| Operation | Endpoint |
|---|---|
| allocate (W1) | `POST /api/build/{id}/allocate/` |
| issue, hold, cancel | `POST /api/build/{id}/issue/`, `.../hold/`, `.../cancel/` |
| create output, complete outputs, finish (W2) | `POST .../create-output/`, `.../complete/`, `.../finish/` |
| read-backs | `GET /api/build/{id}/`, `/api/build/line/`, `/api/build/item/`, `/api/stock/{id}/` |

It was written from the live `/api/schema/` of the pinned app and corrected against the pinned source.
The live schema:
- types decimals as strings with a pattern and no minimum;
- omits the "> 0" rule and the runtime "≤ unallocated stock" limit;
- lists only success responses;
- does not say that a build line must belong to the build in the URL (see DC-05).

The spec separates four kinds of constraint:

| Kind | Where | Example |
|---|---|---|
| Static schema constraint | Standard keywords | `quantity`: `multipleOf 0.00001`, `minimum 0` with `exclusiveMinimum`, `maximum 9999999999.99999` (10 integer digits) |
| Runtime business rule | `x-sqe-runtime-maximum` | allocate `quantity` ≤ `available_quantity` of the referenced stock item; complete `quantity` ≤ `output_quantity` |
| Test-fixture value | [`openapi/fixture-context.json`](../tests/team/api/openapi/fixture-context.json) | `available_quantity = 100` (SQE-W1 stock), `output_quantity = 5`; symbolic ids such as `$line:W1` |
| Justified assumption | `x-sqe-invalid-references` | A-07: a build line of another build is invalid (DC-05) |

The fixture's stock of 100 is **not** an application limit. It only resolves the runtime rule for our
fixture.

## 2. Generator algorithm

[`tests/team/api/generate_test_data.py`](../tests/team/api/generate_test_data.py) uses the standard library only.
1. **Flatten** each operation's path and query parameters and its request body into leaf inputs (for
   example `items[0].quantity`). `$ref` is resolved and read-only fields are skipped.
2. **Build one valid base request** per operation from the `x-sqe-valid-example` values.
3. **Derive partitions** for each leaf from its keywords. Each case changes **only that leaf**:

   | Input type | Cases generated |
   |---|---|
   | Decimal number | 3-point BVA at the lower bound and the effective upper bound (`min(maximum, runtime maximum)`), step = `multipleOf`, using `decimal.Decimal` and emitted as strings; EP: inside the range, below the minimum, above the runtime and schema maximum, too many decimal places, wrong type, null, omitted |
   | Integer with minimum or maximum | BVA with step 1 |
   | Identifier | Valid fixture reference, nonexistent id, listed incompatible references, wrong type, null, omitted |
   | Integer or string enum | Every member, plus one non-member |
   | Boolean | true, false, a non-boolean, null, omitted |
   | String length limits | BVA on length |
   | Array `minItems` | Empty list, wrong type, omitted |

   Path parameters get no null or omitted cases, because those would be a different URL.
4. **Report unsupported features.** An unknown keyword or type raises `UnsupportedSchema` instead of
   being ignored.
5. **Write deterministic output.** The output is sorted JSON with no timestamps, carrying the spec's
   SHA-256, to [`tests/team/api/generated/test_data.json`](../tests/team/api/generated/test_data.json).

Each case records:
- a stable ID (`operation:location:input:technique:partition`);
- the endpoint and the input;
- the technique and the partition or boundary description;
- the value and the expected validity;
- the FR/BR and source reference;
- the full request (body, path and query), still with symbolic references.

Current output: **11 operations, 35 inputs, 184 cases**:
- **154 EP** and **30 BVA**, forming **10 three-point sets**: allocate `quantity` (lower and upper),
  create-output `quantity` (lower and upper), complete `quantity` (lower and upper), `batch_code` and
  `notes` lengths, and the two `limit` parameters;
- **81** expected valid and **103** expected invalid.

## 3. How pytest consumes the generated data

[`tests/team/api/test_generated_data.py`](../tests/team/api/test_generated_data.py) loads the generated file
(or `SQE_GENERATED_FILE`), resolves the symbolic references to real ids from the SQE fixture, and
parameterises the real HTTP requests:

- **`build_allocate`** (all 36 cases) on BO9001:
  - valid cases expect 201, and read back exactly the requested allocation on BO9001 with the stock
    reserved but not consumed;
  - invalid cases expect 400 (404 for the path `id`), with the error reported at that input and no
    change to any allocation, stock or status.
- **`build_finish`** (all 19 cases) on BO9002 in its PENDING baseline. A PENDING build can never finish,
  so these check **input validation** only:
  - invalid values must produce a format error for that field;
  - valid values must not, although they may still meet a business-rule error or the state rule;
  - nothing may change.
- The other operations are generated and inventoried but **not executed**. Their **129 cases are PENDING**:

  | Operation | Generated cases | Status |
  |---|---|---|
  | `build_allocate` | 36 | **Executed** (35 pass; 1 xfail strict = DC-05) |
  | `build_finish` | 19 | **Executed** (input validation; 19 pass) |
  | `build_complete_outputs` | 53 | PENDING |
  | `build_create_output` | 31 | PENDING |
  | `build_cancel` | 13 | PENDING |
  | `build_issue`, `build_hold` | 3 + 3 | PENDING |
  | `build_line_list`, `build_item_list` | 10 + 10 | PENDING |
  | `build_read`, `stock_read` | 3 + 3 | PENDING |
  | **Total** | **184** | **55 executed, 129 PENDING** |

  PENDING cases are inputs to later API work. They are not results and count towards no coverage figure.

None of the executed cases creates a completed build, so no fixture archives are produced.

The generated case for "build line of another build" is marked `xfail(strict=True)`, linked to **DC-05**.
If InvenTree ever starts rejecting such a line, the test will start passing and pytest will report the
change.

[`tests/team/api/test_generator.py`](../tests/team/api/test_generator.py) checks the generator itself
(GEN-01 to GEN-09). GEN-09 fails if the generated file is out of date with the spec.

**Regenerate after editing the spec:**

```powershell
python tests/team/api/generate_test_data.py
```

## 4. Changing two constraints and regenerating (viva demonstration)

```powershell
python tests/team/api/openapi/make_constraint_demo.py out/constraint-demo
```

This derives a **demo copy** of the spec with two changed requirements for the allocation quantity. The
authoritative spec is not touched.
- **C1 (precision):** `multipleOf` changes from 0.00001 to 0.01.
- **C2 (lower limit):** "> 0" (exclusive) changes to "≥ 1" (inclusive).

The script regenerates data from both specs and prints a case-by-case diff. Result: the same 184 cases,
11 quantity cases with changed values, and one partition (`lower-at`) changing from invalid (0) to
valid (1.00). The full table is in [evidence/phase06c/constraint-demo/](../evidence/phase06c/constraint-demo/).

**Specification change is not implementation change.** Running the API tests from the demo data
against the unchanged application:

```powershell
docker run --rm --network inventree_default -v "${PWD}:/work" -w /work --env-file local/sqe-test.env -e SQE_BASE_URL=http://inventree-server:8000 -e SQE_GENERATED_FILE=out/constraint-demo/test_data.demo.json sqe-inventree-test:1.7.3 python -m pytest -c tests/team/api/pytest.ini -p no:django -k quantity tests/team/api/test_generated_data.py
```

- **Predicted result:** 2 failures, `lower-below` 0.99 and `invalid-too-many-decimal-places` 50.501, because
  InvenTree still accepts 5 decimal places and any value above 0.
- **Actual result:** 2 failed, 12 passed.

To make the application follow C1 and C2, the serializer would have to change. That would show up as a
documented upstream change in a PR, and the authoritative spec would then be updated to match.

## 5. Limitations

- **Hand-maintained spec.** If upstream changes, re-derive the spec from `/api/schema/` and the source.
- **Not executed:** create-output, complete, issue, hold, cancel and the read-back parameters. Running them
  needs W2 state changes, and completions add fixture archives.
- **Finish cases check input format only.** The business rules of the finish flags are tested by API-W2-03
  to API-W2-07.
- **Limited keyword support.** Only the keywords actually used by these endpoints are supported (§2).
  Others are reported as unsupported.
- **Runtime limits** come from the fixture context. If the fixture quantities change, the context must
  change with them.
- **Rounding of out-of-range values.** With a coarser step, the "above schema maximum" value is rounded
  to the step (for example 10000000000.01). It stays invalid either way.
- **Speed.** The executed generated suite takes about 7 minutes, because every case restores both
  fixture builds.

## 6. Input inventory (generated from the spec)

Re-create it with `python tests/team/api/generate_test_data.py --inventory-md <file>`. *EP* = equivalence
partitioning, *BVA* = 3-point boundary value analysis (each listed boundary has below, at and above points).

| Endpoint | Method | Input | In | Type | Req. | Valid classes | Invalid classes | Lower | Upper | Step | BVA points | Technique | Source | FR/BR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `/api/build/{id}/allocate/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-01 |
| `/api/build/{id}/allocate/` | POST | `items` | body | array | yes | - | invalid-empty-list, invalid-wrong-type, omitted | - | - | - | - | EP | live schema | FR-01 |
| `/api/build/{id}/allocate/` | POST | `items[0].build_line` | body | integer | yes | valid-reference | invalid-line-of-another-build, invalid-nonexistent-id, invalid-wrong-type, null, omitted | - | - | - | - | EP | serializers.py L880-907 | FR-01 |
| `/api/build/{id}/allocate/` | POST | `items[0].stock_item` | body | integer | yes | valid-reference | invalid-nonexistent-id, invalid-stock-item-of-another-part, invalid-wrong-type, null, omitted | - | - | - | - | EP | serializers.py L909-923, L959-964 | FR-04 |
| `/api/build/{id}/allocate/` | POST | `items[0].quantity` | body | number | yes | valid-representative | invalid-above-runtime-maximum, invalid-above-schema-maximum, invalid-below-minimum, invalid-too-many-decimal-places, invalid-wrong-type, null, omitted | > 0 | <= available_quantity (fixture: 100); schema max 9999999999.99999 | 1e-05 | lower-below, lower-at, lower-above, upper-below, upper-at, upper-above | BVA + EP | serializers.py L925-934, L966-980 | FR-02, FR-03, BR-01 |
| `/api/build/{id}/allocate/` | POST | `items[0].output` | body | integer | no | null, omitted | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | serializers.py L936-943, L983-997 | FR-05 |
| `/api/build/{id}/issue/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-07 |
| `/api/build/{id}/hold/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-07 |
| `/api/build/{id}/cancel/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-07 |
| `/api/build/{id}/cancel/` | POST | `remove_allocated_stock` | body | boolean | no | false, omitted, true | invalid-wrong-type, null | - | - | - | - | EP | live schema | FR-12 |
| `/api/build/{id}/cancel/` | POST | `remove_incomplete_outputs` | body | boolean | no | false, omitted, true | invalid-wrong-type, null | - | - | - | - | EP | live schema | FR-12 |
| `/api/build/{id}/create-output/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-07 |
| `/api/build/{id}/create-output/` | POST | `quantity` | body | number | yes | valid-representative | invalid-below-minimum, invalid-too-many-decimal-places, invalid-wrong-type, null, omitted | > 0 | 9999999999.99999 | 1e-05 | lower-below, lower-at, lower-above, upper-below, upper-at, upper-above | BVA + EP | serializers.py L355-400 | FR-07 |
| `/api/build/{id}/create-output/` | POST | `batch_code` | body | string | no | omitted, valid-text | - | - | - | - | length-max-below, length-max-at, length-max-above | BVA + EP | live schema | FR-07 |
| `/api/build/{id}/create-output/` | POST | `serial_numbers` | body | string | no | omitted, valid-text | - | - | - | - | - | EP | serializers.py L426-440 (not applicable to the untracked fixture) | FR-07 |
| `/api/build/{id}/create-output/` | POST | `location` | body | integer | no | null, omitted | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | live schema | FR-07 |
| `/api/build/{id}/create-output/` | POST | `auto_allocate` | body | boolean | no | false, null, omitted, true | invalid-wrong-type | - | - | - | - | EP | live schema | FR-07 |
| `/api/build/{id}/complete/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-07 |
| `/api/build/{id}/complete/` | POST | `outputs` | body | array | yes | - | invalid-empty-list, invalid-wrong-type, omitted | - | - | - | - | EP | live schema | FR-07 |
| `/api/build/{id}/complete/` | POST | `outputs[0].output` | body | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type, null, omitted | - | - | - | - | EP | serializers.py L257-290 (must be in production and belong to the build) | FR-07 |
| `/api/build/{id}/complete/` | POST | `outputs[0].quantity` | body | number | no | omitted, valid-representative | invalid-above-runtime-maximum, invalid-above-schema-maximum, invalid-below-minimum, invalid-too-many-decimal-places, invalid-wrong-type, null | > 0 | <= output_quantity (fixture: 5); schema max 9999999999.99999 | 1e-05 | lower-below, lower-at, lower-above, upper-below, upper-at, upper-above | BVA + EP | serializers.py L304-340 | FR-07 |
| `/api/build/{id}/complete/` | POST | `location` | body | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type, null, omitted | - | - | - | - | EP | serializers.py L574-589 (structural locations rejected, CD-08) | FR-07 |
| `/api/build/{id}/complete/` | POST | `status_custom_key` | body | integer | no | enum-10, enum-150, enum-50, enum-55, enum-60, enum-65, enum-70, enum-75, enum-85, omitted | invalid-not-in-enum, invalid-wrong-type, null | - | - | - | - | EP | live schema (stock status codes) | FR-07 |
| `/api/build/{id}/complete/` | POST | `accept_incomplete_allocation` | body | boolean | no | false, omitted, true | invalid-wrong-type, null | - | - | - | - | EP | serializers.py L278-290 | FR-07 |
| `/api/build/{id}/complete/` | POST | `notes` | body | string | no | omitted, valid-text | - | - | - | - | length-max-below, length-max-at, length-max-above | BVA + EP | live schema | FR-07 |
| `/api/build/{id}/finish/` | POST | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-07 |
| `/api/build/{id}/finish/` | POST | `accept_overallocated` | body | string | no | enum-accept, enum-reject, enum-trim, omitted | invalid-not-in-enum, null | - | - | - | - | EP | serializers.py L694-705, L730-747 | FR-10, BR-04 |
| `/api/build/{id}/finish/` | POST | `accept_unallocated` | body | boolean | no | false, omitted, true | invalid-wrong-type, null | - | - | - | - | EP | serializers.py L748-765 (CD-01) | FR-09, BR-02 |
| `/api/build/{id}/finish/` | POST | `accept_incomplete` | body | boolean | no | false, omitted, true | invalid-wrong-type, null | - | - | - | - | EP | serializers.py L766-783 (CD-04) | FR-09 |
| `/api/build/{id}/` | GET | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | build/api.py L740-777 (BuildOrderContextMixin.get_build -> 404) | FR-01 |
| `/api/build/line/` | GET | `build` | query | integer | no | omitted, valid-reference | invalid-nonexistent-id, invalid-wrong-type, null | - | - | - | - | EP | build/api.py (BuildLine/BuildItem filters) | FR-01 |
| `/api/build/line/` | GET | `limit` | query | integer | yes | - | invalid-wrong-type, omitted | 1 | - | 1 | lower-below, lower-at, lower-above | BVA + EP | live schema: limit required for paginated lists | FR-01 |
| `/api/build/item/` | GET | `build` | query | integer | no | omitted, valid-reference | invalid-nonexistent-id, invalid-wrong-type, null | - | - | - | - | EP | build/api.py (BuildLine/BuildItem filters) | FR-01 |
| `/api/build/item/` | GET | `limit` | query | integer | yes | - | invalid-wrong-type, omitted | 1 | - | 1 | lower-below, lower-at, lower-above | BVA + EP | live schema: limit required for paginated lists | FR-01 |
| `/api/stock/{id}/` | GET | `id` | path | integer | yes | valid-reference | invalid-nonexistent-id, invalid-wrong-type | - | - | - | - | EP | live schema |  |
