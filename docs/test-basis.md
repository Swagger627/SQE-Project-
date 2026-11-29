# Test basis: Weblate 2026.11.2, Translation and Review

Expected behaviour comes from the pinned source (`upstream/weblate`, commit `3562388`) and the English documentation
in `upstream/weblate/docs/`, and was checked against the running application in Phase 01B. `S/` =
`upstream/weblate/weblate/`. The four rules are specified in [business-rules.md](business-rules.md); requirements
in [requirements.md](requirements.md).

## 1. Sources used

| Source | Used for |
|---|---|
| `S/api/views.py`, `S/api/serializers.py` | API path of W1/W2 (F01-F04) |
| `S/trans/views/edit.py`, `S/trans/forms.py` | Browser path of W1/W2 (F05-F08) |
| `S/trans/models/unit.py`, `S/trans/validators.py`, `S/checks/chars.py`, `S/trans/models/translation.py` | Saving, length rules, review setting (F09-F16, F20-F22, F25) |
| `S/auth/permissions.py`, `S/auth/data.py` | Permission checks and roles (F17-F19, F23-F27; roles L262-266, per-project teams `ACL_GROUPS` L337-) |
| `S/utils/state.py` (L16-29) | State codes |
| Live OpenAPI schema `GET /api/schema/` (OpenAPI 3.1.1, 133 paths) | Endpoints and input types (see [test-design.md §5](test-design.md#5-api-input-inventory-executed-in-phase-03-the-generator-reads-teststeamapiopenapisqe-units-apijson)) |
| Docs: `docs/workflows.rst` (reviews, L308-), `docs/admin/checks.rst` (enforcing checks, L102-), `docs/admin/projects.rst` (enforced checks, L1015-1027), `docs/formats.rst` (translation flags, L101-), `docs/api.rst` (`PATCH /api/units/`, L3129-) | Intended behaviour |

## 2. Business rules

BR-01 length (boundary), BR-02 approval (A ∧ B), BR-03 approved protection (C1 ∧ C2 ∧ ¬C3), BR-04 text/state
consistency: see [business-rules.md](business-rules.md) for descriptions, exact source and preliminary results.

## 3. Assumptions and justifications

| ID | Assumption | Justification |
|---|---|---|
| A-01 | The REST API and the web editor apply the same rules | Both reach `Unit.translate` (F09) and the same permission checks. Confirmed in Phase 01B for W1, W2, BR-01 and BR-03: every UI action matched the API read-back (`evidence/phase01b/ui/`). |
| A-02 | A *Needs rewriting* (11) result for over-length text counts as "the rule did not accept the translation as finished" | Weblate stores the text but does not count it as translated (`docs/admin/checks.rst`, enforcing checks). The hard limit is the only outright refusal. |
| A-03 | "Send back for editing" in W2 is a reviewer setting state 10 | The API and editor offer *Needs editing*. The suggestion-based review flow is out of scope. |
| A-04 | A signed-in user who is in no project team is a valid third access role for negative tests (FR-06) | Weblate's private access control hides the project from non-members. The fixture will add `sqe_outsider` in Phase 03 (seed change, no business-logic change).  **Implemented in Phase 03:** seed creates `sqe_outsider` with no team. Observed: 404 for reads and writes of the private project. |
| A-05 | The fixture's flag value N = 20 represents the general rule | The formula H = 10·(N+100) and the check are parameterised by N. A second N value is covered by unit tests (F12, F13). |

## 4. Observations (triaged in Phase 07: ci-defects-quality-gates.md §9)

Phase 07 triage confirmed OBS-06, OBS-08, OBS-09, OBS-12, OBS-15 and OBS-21 as defects (GitHub issues #4-#9);
the other observations were classified as observations, environmental limitations or not defects. The rows below
keep the original wording.

| ID | Observation | Evidence |
|---|---|---|
| OBS-01 | Through the API, the view's "Can not use non empty state with empty target" branch (F02 L4891-4894) cannot be reached with `target: [""]`, because the serializer already refuses blank text (F03). White-box decision: unit test it directly, or justify it as unreachable through the API. | `evidence/phase01b/07_api_probe_run3.txt` (BR-04) |
| OBS-02 | A reviewer who approves an over-length text gets **200**, but the unit is stored as state 11, not the requested 30. **Closed in Phase 03:** the response body itself reports `state: 11` (`evidence/phase03/01_probe_api_inputs.txt`, test T13), so the API reports what it stored. Not a weakness. | `07_api_probe_run3`; Phase 03 T13 |
| OBS-03 | The hard limit is 10·(N+100), far above N. Only the enforced check limits text at N, and only by changing the state. | BR-01 |
| OBS-04 | Weblate creates a glossary component automatically for every project, so the SQE project has 2 components | `06_seed_run2` |
| OBS-05 | The editor does not limit length on the client (no `maxlength`; the counter shows `21/20`). Both limits are enforced by the server. | `ui/05`-`07` |
| OBS-06 | For a translator on an approved string, the editor disables the save buttons but leaves the text box editable. The server refuses the change anyway (403). | `ui/11`, `07` |
| OBS-07 | Reset keeps Weblate's change history, so a "Has been translated" check can appear on reset strings. It does not block saving. | `ui/02` |
| OBS-08 | The OpenAPI schema does not list the `q` search parameter that `GET /api/translations/…/units/` accepts (`S/api/views.py`, `units` action). | `GET /api/schema/` (Phase 02) |
| OBS-09 | The schema's `StringStateEnum` for unit writes includes 11, 12 and 100, but the view refuses all three for manual writes (BR-04). The specification is wider than the behaviour. | `GET /api/schema/`, BR-04 |
| OBS-10 | **Lenient inputs** (endpoint weaknesses to report). `PATCH /api/units/{id}/`: a non-string text item `[123]` is stored as "123"; `"20"` is accepted as state 20; an empty body `{}` returns 200 and does nothing. `GET …/units/`: `page_size` 0, negative or non-integer is silently ignored, and above 1000 is clamped; an unterminated quote in `q` returns an empty result instead of 400. None of these breaks W1/W2, but clients get no error for malformed input. | `evidence/phase03/01_probe_api_inputs.txt`; generated cases `lenient-*`, `page_size` |
| OBS-11 | Weblate's default API rate limit (5,000 requests per hour per user, 100 per day anonymous) throttles automated test runs with HTTP 429. It is a security control, not a defect. The test environment raises the limit for the admin setup account only (environment.md §8). | `evidence/phase03/03_all_api_run2.txt` |
| OBS-12 | **Missing target gives the plural message** (found by the white-box tests). For `PATCH` with `state` but no `target`, F02 L4865-4867 compares `[]` with `adjust_plurals([])` = `['']` and refuses with 400 "Number of plurals does not match" before L4871 ("Please provide both state and target") is reached. The `not new_target` operand of L4871 can therefore never be true through the API; only `new_state is None` makes that branch reachable. The request is still refused (BR-04 holds), but with a misleading message. | `tests/team/whitebox/test_api_update.py::F02ApiUnitUpdate::test_rule_rejections_leave_unit_unchanged` |
| OBS-13 | **SonarQube findings in the analysed modules are not W1/W2 defects.** S2077 (SQL formatting, `S/trans/models/unit.py` L252, batch update of source units): only quoted model identifiers and column types enter the SQL text, all values are query parameters (as the code comment states); it lowers SonarQube's security rating to C. S3516 (`NewUnitSerializer.validate` always returns its argument, `S/api/serializers.py` L4289; used when adding new strings, not by W1/W2): returning the validated data is the DRF convention for `validate()`. Both are outside the inventoried functions. | `evidence/phase04/` SonarQube results; docs/white-box-testing.md §6 |
| OBS-14 | **Needs editing cleared by editing** (Phase 05). In the editor, changing the text of a *Needs editing* string clears the **Needs editing** tick automatically; a translator who wants to keep the flag must tick it again. Convenient, but not announced. | `tests/team/browser/specs/uc02.spec.js` A1; docs/browser-testing.md §5.3 |
| OBS-15 | **Expired session loses the typed text** (Phase 05). Saving after the session expired shows a "Permission Denied / CSRF verification failed" page (with an explanation and a Sign in link); nothing is stored, but the translator's text is lost. | `uc06.spec.js` E2; docs/browser-testing.md §5.3 |
| OBS-16 | **Over-N text is accepted with a warning** (Phase 05). The counter shows e.g. 26/20 before saving, but the save is not blocked: the text is stored as *Needs rewriting* (11) and only the check panel explains why (BR-01 by design). | `uc06.spec.js` main, `usability.spec.js` UT-02; docs/browser-testing.md §5.3 |
| OBS-17 | **CSP allows inline styles** (Phase 06, ZAP 10055, Medium). Every page's Content-Security-Policy has `style-src 'unsafe-inline' 'self'` (upstream default, the templates use inline styles). `script-src` has no `unsafe-inline` and `object-src`/`frame-src` are `'none'`, so script injection stays blocked; style injection is the remaining exposure. | `evidence/phase06/zap/`; docs/security-testing.md §4 |
| OBS-18 | **Static files lack hardening headers** (Phase 06, ZAP 10021, 10063, 90004, Low). `/static/*` (served by the image's nginx) has no `X-Content-Type-Options`, `Permissions-Policy` or cross-origin isolation headers; Django pages do send `nosniff` (SC-04). | `evidence/phase06/zap/`; docs/security-testing.md §4 |
| OBS-19 | **Language cookie without a SameSite restriction** (Phase 06, ZAP 10054, Low). `django_language` is sent with SameSite None (`LANGUAGE_COOKIE_SAMESITE=None`, Django default). It holds only the interface language; the session cookie is `Lax`. | `evidence/phase06/zap/zap_flows.*`, `security/effective_settings.txt` |
| OBS-20 | **Dependency with a known vulnerability** (Phase 06, pip-audit). msgpack 1.2.1 (pinned by Weblate) has CVE-2026-114613 (fixed in 1.2.3; memory leak / use-after-free when decoding attacker-controlled MessagePack). In this deployment no path decodes MessagePack from user input (kombu uses JSON, django-redis has no msgpack serializer, borgbackup reads Weblate's own archives). Decision: accepted for the test environment, upgrade recommended. | `evidence/phase06/audit/`; docs/security-testing.md §5 |
| OBS-21 | **A cache outage makes a save hang** (Phase 06, recovery test NF-REC-02). With the Valkey container (cache and Celery broker) stopped, `PATCH /api/units/{id}/` gave no answer within the client's 60 s timeout, where a database outage gives an immediate HTTP 500. Nothing was stored and a retry after the restart succeeded (NFR-04 holds), but a user sees a frozen save instead of an error. | `evidence/phase06/recovery/observations.jsonl`; docs/performance-recovery.md §4 |

### Defect candidates (confirmed in the Phase 07 triage)

| ID | Defect candidate | Evidence | Impact |
|---|---|---|---|
| DC-01 | `PUT /api/units/{id}/` ("Performs full update on translation unit", `docs/api.rst` L3143-3153) can never succeed on a translation unit. Without `labels` it gets 400 "This field is required" (the serializer requires it); with `labels` it gets 403 "Source strings properties can be set only on source strings" (`S/api/views.py` L4852-4857). Reproduced for translator, reviewer and admin. | `evidence/phase03/09_probe_put.txt`; tests `test_api_dc01_*` (refusal checked, documented behaviour as strict xfail) | API contract broken for full updates; clients must use PATCH. W1/W2 not blocked (they use PATCH). Confirmed S3 / P3 (issue #3, Phase 07). Linked risk PR-05. |
| DC-02 | A read-only string whose text is filled while read-only does not return to its earlier state when the read-only flag is removed. `Unit.translate(..., STATE_READONLY)` deliberately keeps `original_state` (F09 L3380-3383, comment: used by the "Fill read-only strings" add-on), but `Unit.save_backend` then sets `original_state = state` unconditionally (F22 L2644), so `original_state` becomes 100. When the flag is removed, `Unit.update_state` restores `state = original_state` (L2155-2157), which is now 100. Found by white-box testing. | `tests/team/whitebox/test_dc02.py` (observed behaviour passes; intended behaviour is a strict xfail); `test_unit_save.py::F09Translate::test_read_only_state_original_state` | Outside the W1/W2 user flows (only the add-on saves with state 100). After the flag is removed, filled strings stay read-only and cannot be translated until fixed by hand. Phase 07 triage: confirmed **S2 / P2** (issue #2): a wrong stored state with no workaround in the editor or the API (progress-log §4 S2), even though outside the W1/W2 flows; fixed in the patched application by `patches/weblate/0001` (PR #10, merged `ecb7e96`; issue #2 closed after `main` passed). Not yet reported upstream. |

## 5. Server-side function inventory and white-box scope

Generated by `python scripts/source_inventory.py`. Line ranges and the V(G) estimate (decisions + 1, counted
from the AST) come from the pinned source. V(G) is a **planning estimate**; the hand-drawn CFG of F15 and SonarQube's per-function values are compared in
docs/white-box-testing.md §4. **Phase 04:** the scope was revalidated against the real call paths (no change), and
all 22 in-scope functions reached 100% statement and branch coverage (white-box-testing.md §2-3).

| ID | File (`S/`) | Function | Lines | V(G) est. | Purpose | BR | W1/W2 | Scope |
|---|---|---|---|---|---|---|---|---|
| F01 | `api/views.py` | `UnitViewSet.perform_update` | 4825-4836 | 1 | Delegates to F02 inside a transaction | - | both (API) | Measured, outside gate: no decision |
| F02 | `api/views.py` | `UnitViewSet._perform_unit_update` | 4839-4943 | 32 | API unit update: plural count, read-only, state/target rules, edit and approve permission, translate, flags/labels/explanation on source units | 02, 03, 04 | both (API) | **In scope** |
| F03 | `api/serializers.py` | `UnitWriteSerializer.to_internal_value` | 4263-4267 | 3 | Allows blank text only for state 0 | 04 | W1 | **In scope** |
| F04 | `api/serializers.py` | `UnitWriteSerializer.validate_target` | 4269-4272 | 2 | Hard length check of new text | 01 | W1 | **In scope** |
| F05 | `trans/views/edit.py` | `handle_translate` | 1061-1088 | 8 | Browser POST: form, suggestion or edit, redirect | 03 | both (UI) | Measured, outside gate: request handling. Rule branches are tested through F07, F08, F18 and Playwright. |
| F06 | `trans/views/edit.py` | `perform_translation` | 966-1058 | 14 | Calls F09; user messages, auto-subscribe, watch list | 01 | both (UI) | Measured, outside gate: presentation and profile side effects. The BR-01 message is asserted in Playwright. |
| F07 | `trans/forms.py` | `TranslationForm.__init__` | 773-858 | 12 | Builds the review choices by role, disables them for non-reviewers | 02, 03 | both (UI) | **In scope** |
| F08 | `trans/forms.py` | `TranslationForm.clean` | 860-923 | 15 | Conflict checks, review-state check, length check, maps role and choice to the saved state | 01, 02, 04 | both (UI) | **In scope** |
| F09 | `trans/models/unit.py` | `Unit.translate` | 3288-3436 | 21 | Shared save: normalises text, validates length, stores, applies the enforced-check revert | 01, 04 | both | **In scope**. Format-specific branches (multivalue, glossary TBX terms, DOS line endings, template) are tested or individually justified in Phase 04. |
| F10 | `trans/models/unit.py` | `Unit.prepare_translation_update` | 3236-3286 | 13 | Row lock; source and state conflict detection | 03, 04 | both | **In scope** |
| F11 | `trans/models/unit.py` | `Unit.validate_review_state` | 3217-3234 | 2 | Refuses a save based on an outdated state | 03 | both (UI) | **In scope** |
| F12 | `trans/models/unit.py` | `Unit.get_max_length` | 3590-3608 | 6 | N from the flag, the source length or the fallback | 01 | W1 | **In scope** |
| F13 | `trans/validators.py` | `get_translation_text_max_length` | 58-66 | 2 | H = 10·(N+100) | 01 | W1 | **In scope** |
| F14 | `trans/validators.py` | `validate_translation_text_length` | 69-90 | 4 | Hard limit for new text | 01 | W1 | **In scope** |
| F15 | `trans/validators.py` | `validate_translation_text_change` | 98-125 | 7 | Hard limit for changed text, ignoring stored text | 01 | W1 | **In scope** |
| F16 | `trans/validators.py` | `validate_multivalue_size` | 49-55 | 4 | Size cap for multivalue components | 01 | W1 | **In scope** |
| F17 | `auth/permissions.py` | `check_unit_review` | 773-815 | 12 | `unit.review`: read-only, review enabled, role | 02 | W2 | **In scope** |
| F18 | `auth/permissions.py` | `check_edit_approved` | 818-873 | 13 | `unit.edit`: read-only, **approved protection** (L845-854), then F19 | 03 | both | **In scope (critical module: MCC and MC/DC)** |
| F19 | `auth/permissions.py` | `check_can_edit` | 632-770 | 38 | The edit/approve gate every save passes: object type, e-mail present, enforced 2FA (F24), component lock, contributor agreement, role check (F26), restricted component, **BR-02 denial text** (L725-728), source strings, direct editing (F23), suggestion voting, billing | 02, 03 | both | **In scope**. Branches for other object types (Component, Category, Project) are tested by direct unit calls. |
| F20 | `trans/models/translation.py` | `Translation.enable_review` | 2097-2107 | 4 | Condition A of BR-02 | 02, 03 | W2 | **In scope** |
| F21 | `checks/chars.py` | `MaxLengthCheck.check_target_params` | 569-573 | 1 | Quality check at N | 01 | W1 | **In scope** |
| F22 | `trans/models/unit.py` | `Unit.save_backend` | 2564-2669 | 23 | Stores the unit: **no-change return** for an identical save (L2605-2613, FR-05), **text/state normalisation** (L2640-2643: translated-or-higher with empty text → 0; 0 with text → 20, BR-04), change history, propagation, template sync | 04 | both | **In scope**. Propagation, template and batch branches are tested or individually justified in Phase 04. |
| F23 | `auth/permissions.py` | `check_direct_editing` | 263-296 | 6 | Direct editing restricted by the language's workflow settings (suggestion-only mode) | 03 | W1 | **In scope** |
| F24 | `auth/permissions.py` | `check_enforced_2fa` | 246-248 | 3 | Project requires 2FA for editing | - | both | **In scope** (small; called by F19) |
| F25 | `trans/models/unit.py` | `Unit.adjust_plurals` | 2359-2379 | 6 | Pads or trims the text list to the plural count; F02 refuses a mismatch ("Number of plurals does not match") | 04 | W1 | **In scope** |
| F26 | `auth/permissions.py` | `check_permission` | 299-413 | 26 | Generic role engine: resolves any of Weblate's permissions from teams, roles, project selection and language limits | 02, 03 | both | **Excluded, measured**: shared by every permission in Weblate, not specific to W1/W2. Its outcomes for `unit.edit`, `unit.review` and `unit.override` are asserted through F17, F19 and F23 with real roles. |
| F27 | `auth/permissions.py` | `get_glossary_permission_denial` | 251-260 | 5 | Builds glossary-specific denial texts | - | - | **Excluded, measured**: glossary feature (out of scope); reached from F19 only for glossary permissions |

**Scope decision (revised in the Phase 02 audit).**
- **In the 100% statement-and-branch gate:** the **22 in-scope functions**, about **229 V(G)** in total.
- **Categories:**
  1. *Workflow business logic*: F02, F03, F04, F07, F08, F09, F17, F18, F19, F22.
  2. *Shared helpers needed by the paths*: F10-F16, F20, F21, F23, F24, F25.
  3. *Generic framework and transport*: F01 (no decision), F05 (request dispatch), F26 (role engine), plus
     Django REST Framework, Django forms and the check framework. These are excluded from the gate.
  4. *Presentation and unrelated features*: F06 (messages and profile side effects; the BR-01 message is
     asserted in Playwright), F27 (glossary). Suggestions, glossary, add-ons, VCS, machinery and billing
     management are not inventoried.
  Trivial properties used in the conditions (`Unit.approved` L1441-1442, `Unit.readonly` L1449-1450,
  `Translation.is_readonly` L548-549) have no branches and are covered whenever their callers run.
- **Audit correction:** the first draft excluded F19 as "generic" and F22 as "persistence plumbing". Both
  hold W1/W2 rules:
  - F19 is the edit/approve gate and produces BR-02's denial;
  - F22 holds the FR-05 no-change rule and the BR-04 normalisation.
  They are now in scope, together with the small helpers F23-F25.
- **Not excluded for difficulty:** F02, F09, F19 and F22 contain branches for other features (source-unit
  flags and labels, multivalue and glossary formats, locked components, contributor agreements, 2FA, billing,
  propagation). They stay in scope; each branch is tested or justified line by line in Phase 04.
- **Coverage of the excluded functions (F01, F05, F06, F26, F27) is still measured and reported.**

## 6. Feasibility: white-box, MCC/MC/DC, mutation, SonarQube, CI

These findings come from inspecting the pinned source and the running image. Nothing has been installed or run
for this review.

| Topic | Finding | Simplest setup (planned, Phase 03) |
|---|---|---|
| Test dependencies | `pyproject.toml` group `test`: pytest 9.2.0, pytest-django 4.14.0, coverage 7.17.3, pytest-cov 7.1.0, hypothesis, responses, pytest-xdist. Upstream pytest config: `DJANGO_SETTINGS_MODULE = weblate.settings_test`, `filterwarnings = error`. | Reuse Weblate's own test setup |
| Runtime | `weblate/weblate:2026.11.2.0` already has every runtime dependency, `git` and `uv`. Its code is identical to the pinned source (936/936 files). | `docker/test/Dockerfile`: `FROM` the pinned image + `uv pip install` the pinned test group + Cosmic Ray. Run with `PYTHONPATH=/work/upstream/weblate`, so coverage maps to our committed files. |
| Database | `settings_test.py` uses PostgreSQL through `CI_DB_HOST/PORT/USER/PASSWORD`. Celery runs eagerly; the cache is in memory, so no Redis is needed. | Use the existing `sqe-weblate` PostgreSQL. pytest-django creates a separate `test_*` database, so the fixture database is untouched. |
| Keeping `upstream/` clean | `settings_test.py` writes test data to `BASE_DIR/data-test` (inside `upstream/weblate`), which would make `verify_upstream.py` fail | Set `CI_BASE_DIR=/tmp/sqe-test` (supported by `settings_test.py` L53-56) |
| Test style | Weblate's helpers (`weblate/trans/tests/utils.py`, `ViewTestCase`) create projects from bundled test repositories | Reuse them in `tests/team/unit/` rather than writing new fixtures |
| Resources (estimate) | The test image shares the 1.9 GB base layers, so it adds a few hundred MB. A test run plus PostgreSQL needs about 1.5-2 GB RAM. First build: minutes. | Measured in Phase 03 |
| CFG and cyclomatic complexity | Candidate: **F15** `validate_translation_text_change` (BR-01, 28 lines, estimate 7); alternative F14 (estimate 4) | Hand CFG in Phase 03, compared with SonarQube |
| MCC and MC/DC | **F18** compound `unit.approved and obj.enable_review and not check_unit_review(...)` (3 conditions, all 8 combinations feasible); BR-02 A ∧ B (F17/F20, 4 combinations); F02 BR-04 decisions (2 conditions each) | Tables in [test-design.md](test-design.md) |
| Mutation | mutmut has no custom-operator support. Cosmic Ray supports operator plugins (a small local package). Cosmic Ray mutates whole modules, so the work list is limited to the in-scope line ranges with a small filter script. No upstream edits; `# pragma` filters are not usable. | Cosmic Ray. Custom operators: **CMO-1** (BR-01) changes the hard-limit formula and the length comparisons in `trans/validators.py`. **CMO-2** (BR-02/BR-03) removes `not`, or swaps `and`/`or`, in permission conditions of F17 and F18. |
| SonarQube | Community server image plus the scanner CLI image. It needs about 2 GB RAM. Its Elasticsearch bootstrap checks would require a WSL kernel setting. | Run with `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true` (no global Docker or WSL change). Analyse the in-scope modules and `tests/team`, and import the coverage XML. |
| CI | The repository is private, so GitHub-hosted minutes are limited by the plan, and a full Cosmic Ray run is long | Every PR: unit tests, SonarQube (service container) and mutation of the in-scope modules only, with the threshold justified from local results; the full mutation run is local. Timing is measured in Phase 03 (risk PJ-03). |

**Blockers:** none found. The scope is larger after the audit (22 functions, about 229 V(G)), so it is the main risk (PJ-01, raised to 16). The other main risks are laptop memory when
SonarQube, Weblate and the tests run together (PJ-02), and CI minutes (PJ-03). See
[risk-register.md](risk-register.md).
