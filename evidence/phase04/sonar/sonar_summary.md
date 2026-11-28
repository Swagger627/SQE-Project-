# SonarQube results (project sqe-weblate)

Quality gate (Sonar way, unchanged): **OK**

| Condition | Metric | Operator | Threshold | Actual | Status |
|---|---|---|---|---|---|

## Project measures (application modules + test code)

| Metric | Value |
|---|---|
| ncloc | 25334 |
| functions | 1154 |
| complexity | 4444 |
| cognitive_complexity | 4552 |
| duplicated_lines_density | 0.1 |
| duplicated_blocks | 2 |
| duplicated_lines | 32 |
| bugs | 0 |
| vulnerabilities | 1 |
| code_smells | 1 |
| security_hotspots | 0 |
| sqale_index | 2 |
| sqale_debt_ratio | 0.0 |
| sqale_rating | A |
| reliability_rating | A |
| security_rating | C |
| security_review_rating | A |
| coverage | 34.7 |
| line_coverage | 40.5 |
| branch_coverage | 17.5 |
| lines_to_cover | 13038 |
| uncovered_lines | 7761 |
| conditions_to_cover | 4382 |
| uncovered_conditions | 3614 |
| software_quality_maintainability_issues | 2 |
| software_quality_reliability_issues | 0 |
| software_quality_security_issues | 1 |
| software_quality_maintainability_rating | A |
| software_quality_reliability_rating | A |
| software_quality_security_rating | C |

## Per file

| File | ncloc | complexity | cognitive | code smells | bugs | vulnerabilities | hotspots | duplicated % | coverage % |
|---|---|---|---|---|---|---|---|---|---|
| `upstream/weblate/weblate/api/serializers.py` | 4720 | 749 | 733 | 1 | None | None | None | None | 35.0 |
| `upstream/weblate/weblate/api/views.py` | 5488 | 693 | 722 | None | None | None | None | None | 25.0 |
| `upstream/weblate/weblate/auth/permissions.py` | 1406 | 360 | 373 | None | None | None | None | None | 37.8 |
| `upstream/weblate/weblate/checks/chars.py` | 568 | 158 | 133 | None | None | None | None | None | 57.9 |
| `upstream/weblate/weblate/trans/forms.py` | 4711 | 686 | 611 | None | None | None | None | None | 31.7 |
| `upstream/weblate/weblate/trans/models/translation.py` | 3211 | 619 | 768 | None | None | None | None | 0.8 | 23.5 |
| `upstream/weblate/weblate/trans/models/unit.py` | 3164 | 755 | 759 | None | None | 1 | None | None | 60.5 |
| `upstream/weblate/weblate/trans/validators.py` | 169 | 49 | 39 | None | None | None | None | None | 58.8 |
| `upstream/weblate/weblate/trans/views/edit.py` | 1897 | 375 | 414 | None | None | None | None | None | 26.4 |

Test files analysed as test code (Sonar computes no size or complexity measures for them): 31.

## Issues

| # | Code | Rule | Type / impact | Severity | Location | W1/W2 function | Message |
|---|---|---|---|---|---|---|---|
| 1 | application | python:S3516 | CODE_SMELL / MAINTAINABILITY:BLOCKER | BLOCKER | `upstream/weblate/weblate/api/serializers.py:4289` |  | Refactor this method to not always return the same value. |
| 2 | application | python:S2077 | VULNERABILITY / SECURITY:MEDIUM, MAINTAINABILITY:LOW | MAJOR | `upstream/weblate/weblate/trans/models/unit.py:252` |  | Make sure that formatting this SQL query is safe here. |

## Security hotspots

| # | Rule | Category | Probability | Location | W1/W2 function | Message |
|---|---|---|---|---|---|---|

## Cyclomatic complexity per inventoried function (Sonar rule python:FunctionComplexity, threshold 0)

| ID | Function | Sonar complexity | AST estimate (source_inventory.py) |
|---|---|---|---|
| F01 | `UnitViewSet.perform_update` | 1 | 1 |
| F02 | `UnitViewSet._perform_unit_update` | 29 | 32 |
| F03 | `UnitWriteSerializer.to_internal_value` | 3 | 3 |
| F04 | `UnitWriteSerializer.validate_target` | 2 | 2 |
| F05 | `handle_translate` | 7 | 8 |
| F06 | `perform_translation` | 13 | 14 |
| F07 | `TranslationForm.__init__` | 11 | 12 |
| F08 | `TranslationForm.clean` | 14 | 15 |
| F09 | `Unit.translate` | 20 | 21 |
| F10 | `Unit.prepare_translation_update` | 13 | 13 |
| F11 | `Unit.validate_review_state` | 2 | 2 |
| F12 | `Unit.get_max_length` | 6 | 6 |
| F13 | `get_translation_text_max_length` | 1 | 2 |
| F14 | `validate_translation_text_length` | 4 | 4 |
| F15 | `validate_translation_text_change` | 7 | 7 |
| F16 | `validate_multivalue_size` | 4 | 4 |
| F17 | `check_unit_review` | 11 | 12 |
| F18 | `check_edit_approved` | 12 | 13 |
| F19 | `check_can_edit` | 33 | 38 |
| F20 | `Translation.enable_review` | 4 | 4 |
| F21 | `MaxLengthCheck.check_target_params` | 1 | 1 |
| F22 | `Unit.save_backend` | 22 | 23 |
| F23 | `check_direct_editing` | 6 | 6 |
| F24 | `check_enforced_2fa` | 3 | 3 |
| F25 | `Unit.adjust_plurals` | 5 | 6 |
| F26 | `check_permission` | 26 | 26 |
| F27 | `get_glossary_permission_denial` | 5 | 5 |
