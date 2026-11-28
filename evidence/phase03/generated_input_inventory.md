| Method | Endpoint | Input | In | Valid classes | Invalid classes | 3-point BVA (✓ accepted, ✗ refused) | Cases | FR |
|---|---|---|---|---|---|---|---|---|
| PATCH | `/api/units/{id}/` | `all` | request | baseline | - | - | 1 | FR-01, FR-04 |
| PATCH | `/api/units/{id}/` | `id` | path | valid-reference | invalid-nonexistent, invalid-wrong-type | - | 3 | FR-01, FR-04 |
| PATCH | `/api/units/{id}/` | `target` | body | - | omitted, null, wrong-type | item-count=0 ✗, item-count=1 ✓, item-count=2 ✗ | 6 | FR-01, FR-02, FR-03 |
| PATCH | `/api/units/{id}/` | `target[0]` | body | valid-representative, lenient-integer-item | - | length-minLength-below=0 ✗, length-minLength-at=1 ✓, length-minLength-above=2 ✓, length-check-below=19 ✓, length-check-at=20 ✓, length-check-above=21 ✓, length-hard-below=1199 ✓, length-hard-at=1200 ✓, length-hard-above=1201 ✗ | 11 | FR-01, FR-02, FR-03 |
| PATCH | `/api/units/{id}/` | `state` | body | enum-10, enum-20, lenient-numeric-string | enum-0, enum-11, enum-12, enum-30, enum-100, omitted, null, wrong-type, not-in-enum | - | 12 | FR-04, FR-08, FR-09 |
| PATCH | `/api/units/{id}/` | `explanation` | body | omitted | provided-valid, null | - | 3 | FR-01 |
| PATCH | `/api/units/{id}/` | `labels` | body | omitted | provided-valid, null | - | 3 | FR-01 |
| PATCH | `/api/units/{id}/` | `extra_flags` | body | omitted | provided-valid, null | - | 3 | FR-06 |
| GET | `/api/units/{id}/` | `all` | request | baseline | - | - | 1 | FR-07 |
| GET | `/api/units/{id}/` | `id` | path | valid-reference | invalid-nonexistent, invalid-wrong-type | - | 3 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `all` | request | baseline | - | - | 1 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `project` | path | valid-reference | invalid-nonexistent | - | 2 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `component` | path | valid-reference | invalid-nonexistent | - | 2 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `language` | path | valid-reference | invalid-nonexistent | - | 2 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `page` | query | omitted | wrong-type | min-below+max-below=0 ✗, min-at+max-at=1 ✓, min-above+max-above=2 ✗ | 5 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `page_size` | query | omitted, wrong-type | - | min-below=0 ✓, min-at=1 ✓, min-above=2 ✓, max-below=999 ✓, max-at=1000 ✓, max-above=1001 ✓ | 8 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/units/` | `q` | query | omitted, valid-state-filter-match, valid-state-filter-no-match | invalid-query-syntax | - | 4 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `all` | request | baseline | - | - | 1 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `project` | path | valid-reference | invalid-nonexistent | - | 2 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `component` | path | valid-reference | invalid-nonexistent | - | 2 | FR-07 |
| GET | `/api/translations/{project}/{component}/{language}/` | `language` | path | valid-reference | invalid-nonexistent | - | 2 | FR-07 |
