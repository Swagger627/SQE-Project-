# Function-level coverage (selected W1/W2 scope)

Source: `coverage.json` (coverage.py, branch mode). Body lines from the pinned source AST.

| ID | Function | Body lines | Statements | Stmt % | Branches | Branch % | Missing lines | Missing branches (from→to; negative = exit) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| F01 | `api/views.py` `UnitViewSet.perform_update` | 4826-4836 | 4/4 | 100.0 | 0/0 | 100.0 | - | - | excluded (measured) |
| F02 | `api/views.py` `UnitViewSet._perform_unit_update` | 4840-4943 | 63/63 | 100.0 | 38/38 | 100.0 | - | - | in scope |
| F03 | `api/serializers.py` `UnitWriteSerializer.to_internal_value` | 4265-4267 | 3/3 | 100.0 | 2/2 | 100.0 | - | - | in scope |
| F04 | `api/serializers.py` `UnitWriteSerializer.validate_target` | 4270-4272 | 3/3 | 100.0 | 2/2 | 100.0 | - | - | in scope |
| F05 | `trans/views/edit.py` `handle_translate` | 1066-1088 | 9/17 | 52.9 | 5/12 | 41.7 | 1068, 1069, 1074, 1076, 1077, 1079, 1083, 1088 | 1067→1068, 1073→1074, 1075→1076, 1076→1077, 1076→1079, 1082→1083, 1086→1088 | excluded (measured) |
| F06 | `trans/views/edit.py` `perform_translation` | 968-1058 | 21/33 | 63.6 | 7/14 | 50.0 | 990, 991, 992, 993, 996, 1000, 1004, 1005, 1020, 1032, 1051, 1056 | 995→996, 999→1000, 1003→1004, 1008→1019, 1019→1020, 1031→1032, 1036→1051 | excluded (measured) |
| F07 | `trans/forms.py` `TranslationForm.__init__` | 774-858 | 42/42 | 100.0 | 16/16 | 100.0 | - | - | in scope |
| F08 | `trans/forms.py` `TranslationForm.clean` | 861-923 | 27/27 | 100.0 | 18/18 | 100.0 | - | - | in scope |
| F09 | `trans/models/unit.py` `Unit.translate` | 3317-3436 | 48/48 | 100.0 | 28/28 | 100.0 | - | - | in scope |
| F10 | `trans/models/unit.py` `Unit.prepare_translation_update` | 3244-3286 | 26/26 | 100.0 | 12/12 | 100.0 | - | - | in scope |
| F11 | `trans/models/unit.py` `Unit.validate_review_state` | 3219-3234 | 6/6 | 100.0 | 2/2 | 100.0 | - | - | in scope |
| F12 | `trans/models/unit.py` `Unit.get_max_length` | 3593-3608 | 10/10 | 100.0 | 8/8 | 100.0 | - | - | in scope |
| F13 | `trans/validators.py` `get_translation_text_max_length` | 62-66 | 5/5 | 100.0 | 0/0 | 100.0 | - | - | in scope |
| F14 | `trans/validators.py` `validate_translation_text_length` | 82-90 | 9/9 | 100.0 | 6/6 | 100.0 | - | - | in scope |
| F15 | `trans/validators.py` `validate_translation_text_change` | 109-125 | 12/12 | 100.0 | 8/8 | 100.0 | - | - | in scope |
| F16 | `trans/validators.py` `validate_multivalue_size` | 51-55 | 2/2 | 100.0 | 2/2 | 100.0 | - | - | in scope |
| F17 | `auth/permissions.py` `check_unit_review` | 788-815 | 20/20 | 100.0 | 20/20 | 100.0 | - | - | in scope |
| F18 | `auth/permissions.py` `check_edit_approved` | 833-873 | 21/21 | 100.0 | 18/18 | 100.0 | - | - | in scope |
| F19 | `auth/permissions.py` `check_can_edit` | 646-770 | 52/52 | 100.0 | 46/46 | 100.0 | - | - | in scope |
| F20 | `trans/models/translation.py` `Translation.enable_review` | 2099-2107 | 7/7 | 100.0 | 4/4 | 100.0 | - | - | in scope |
| F21 | `checks/chars.py` `MaxLengthCheck.check_target_params` | 572-573 | 2/2 | 100.0 | 0/0 | 100.0 | - | - | in scope |
| F22 | `trans/models/unit.py` `Unit.save_backend` | 2585-2669 | 29/29 | 100.0 | 18/18 | 100.0 | - | - | in scope |
| F23 | `auth/permissions.py` `check_direct_editing` | 275-296 | 11/11 | 100.0 | 10/10 | 100.0 | - | - | in scope |
| F24 | `auth/permissions.py` `check_enforced_2fa` | 248-248 | 1/1 | 100.0 | 0/0 | 100.0 | - | - | in scope |
| F25 | `trans/models/unit.py` `Unit.adjust_plurals` | 2362-2379 | 11/11 | 100.0 | 10/10 | 100.0 | - | - | in scope |
| F26 | `auth/permissions.py` `check_permission` | 307-413 | 17/25 | 68.0 | 15/22 | 68.2 | 308, 315, 329, 340, 353, 392, 412, 413 | 307→308, 309→315, 328→329, 339→340, 352→353, 391→392, 393→412 | excluded (measured) |
| F27 | `auth/permissions.py` `get_glossary_permission_denial` | 252-260 | 6/9 | 66.7 | 5/8 | 62.5 | 255, 257, 259 | 254→255, 256→257, 258→259 | excluded (measured) |

## Totals

| Scope | Statements | Stmt % | Branches | Branch % |
|---|---|---|---|---|
| **22 in-scope functions (100% gate)** | 410/410 | **100.0** | 268/268 | **100.0** |
| 5 excluded functions (measured only) | 57/88 | 64.8 | 32/56 | 57.1 |
| Whole Weblate package (for comparison; tests target only W1/W2) | 34716/134241 | 25.9 | 2782/33176 | 8.4 |
