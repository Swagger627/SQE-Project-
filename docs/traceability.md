# Requirements traceability

Every requirement links to its rule, the source functions, risks, planned tests and evidence. Test IDs are
**PLANNED** placeholders until executable tests exist. Phase 01B probes are listed as *preliminary evidence*,
not as formal verification.

- **Status** (defined in [progress-log.md](progress-log.md#1-gqm-definitions)): NOT TESTED, PARTIALLY TESTED,
  FULLY VERIFIED.
- **Test-ID prefixes:**

  | Prefix | Level |
  |---|---|
  | UT | Unit (white-box) |
  | API | API and integration |
  | PW | Playwright |
  | NF | Non-functional |

## 1. Matrix

| FR | BR | Source (Fxx) | Risks | Unit tests (PLANNED) | API tests (PLANNED) | Browser tests (PLANNED) | Non-functional (PLANNED) | Preliminary evidence | Status |
|---|---|---|---|---|---|---|---|---|---|
| FR-01 Save a valid translation | BR-04 | F02, F03, F04, F09, F14; UI F05, F06, F08 | PR-05, PR-07, PR-10 | UT-BR04-01 (text, 20) | API-GEN target/state classes; API-ST-T01; read-back API-RB-01 | PW-UC01 main, A1 | NF-K6-01/02 (RC-03), NF-REC-01 | `07_api_probe_run3` W1; `ui/02`-`04` | NOT TESTED |
| FR-02 Over N → Needs rewriting | BR-01 | F21, F09, F06 | PR-04, PR-12 | UT-BR01-01…06 (N boundary, enforced on/off) | API-BVA-N (19/20/21), API-DT04-1…3 | PW-UC06 main, A1 | NF-A11Y-01 (message) | `07` BR-01; `ui/05`, `06` | NOT TESTED |
| FR-03 Over H → refused | BR-01 | F13, F14, F15, F04, F08 | PR-04 | UT-BR01-07…12 (H boundary, `allow_stored`) | API-BVA-H (1199/1200/1201), API-DT04-4 | PW-UC06 E1, PW-UC01 E1 | - | `07` BR-01; `ui/07` | NOT TESTED |
| FR-04 Text/state mismatch refused | BR-04 | F02 (L4871-4894), F03, F22 (L2640-2643), F25 | PR-03 | UT-BR04-02…10 (incl. OBS-01 branch), UT-F22-NORM, UT-F25-xx | API-DT03-xx (one invalid value each), API-ST-D02/D03/D09 | - | - | `07` BR-04 | NOT TESTED |
| FR-05 Repeat is idempotent | BR-04 | F09, F22 (L2605-2613), F06 | PR-06, PR-11 | UT-F09-REP | API-REP-01…03 (repeat each write, count units and changes) | PW-UC02 A2 | NF-REC-01 (no duplicate after retry) | `07` repeat | NOT TESTED |
| FR-06 No edit without rights | BR-03 | F18, F19, F24; F26 (black box) | PR-13 | UT-F18-RO (read-only branch), UT-F19-xx (lock, agreement, e-mail, 2FA, billing) | API-ACC-01…04 (anonymous 401/404, non-member 404) | PW-SEC-04 (anonymous), PW-UC05 E2 | NF-ZAP-01, NF-AUDIT-01 | `07` access, `10_role_probe` | NOT TESTED |
| FR-07 Reviewer sees text and state | - | F07, API read | PR-05 | UT-F07-01…04 (choices by role) | API-RB-02 (GET after W1) | PW-UC03 main (state shown) | - | `ui/08` | NOT TESTED |
| FR-08 Reviewer approves | BR-02 | F02 L4900-4903, F17, F20, F08 | PR-01 | UT-BR02-1 (MC/DC R1) | API-DT01-1, API-ST-T04, API-ST-T12 | PW-UC03 main, A1, A2; PW-SEC-03 | - | `07` W2; `ui/09` | NOT TESTED |
| FR-09 Approval refused unless A ∧ B | BR-02 | F17, F19, F20 | PR-01, PR-09 | UT-BR02-2…4, UT-F20-xx (MCC) | API-DT01-2…4, API-ST-D01/D04/D05/D08 | PW-UC03 E1, PW-SEC-01 | - | `07` BR-02 | NOT TESTED |
| FR-10 Send back, then correct | BR-04 | F02, F08, F09 | PR-05, PR-07 | UT-F08-xx (review choice → state) | API-ST-T05, T06, T07, T10 | PW-UC04 main, A1, A2; PW-UC02 main | - | `07` W2 alternative; `ui/10` | NOT TESTED |
| FR-11 Approved units protected | BR-03 | F18 (L845-854), F02 L4896-4898, F07 | PR-02, PR-09 | UT-BR03-1…8 (MCC), MC/DC set R1/R2/R4/R6 | API-DT02-1…8, API-ST-D06/D07, API-ST-T08/T09/T13/T14 | PW-UC05 main, A1, A2, E1; PW-SEC-02 | - | `07` BR-03; `ui/11` | NOT TESTED |
| FR-12 Stale review state refused | BR-03, BR-04 | F08 (L894-899), F10, F11 | PR-08 | UT-F11-01/02, UT-F10-xx | - (the API has no stale-state field) | PW-UC02 E2, PW-UC04 E1 (two browser contexts) | - | none (source only) | NOT TESTED |

## 2. Coverage summary (actual, 2026-11-28)

| Measure | Value |
|---|---|
| Requirements with at least one planned test at every applicable level | 12 / 12 |
| Requirements with preliminary evidence | 11 / 12 (not FR-12) |
| FULLY VERIFIED (GQM-01) | **0 / 12 (0%)**. No formal test has run yet. |
| Business rules linked to a requirement | 4 / 4 |
| High risks linked to a requirement and a D3 test set | PR-01, PR-02, PR-04, PR-07, PR-08 (5/5); PJ-01 is a project risk |

## 3. Rules, risks and tests (reverse view)

| BR | Requirements | Main technique | Risks |
|---|---|---|---|
| BR-01 | FR-02, FR-03 | 3-point BVA, DT-04, CMO-1 | PR-04 |
| BR-02 | FR-08, FR-09 | DT-01, MC/DC, CMO-2 | PR-01, PR-09 |
| BR-03 | FR-06, FR-11, FR-12 | DT-02, MCC/MC/DC (F18), CMO-2 | PR-02, PR-08 |
| BR-04 | FR-01, FR-04, FR-05, FR-10, FR-12 | DT-03, EP, state transitions | PR-03, PR-06 |
