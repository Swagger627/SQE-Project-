# Mutation testing results (Cosmic Ray 8.9.0)

## Session `validators-run2`

| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |
|---|---|---|---|---|---|---|---|---|---|
| 300 | 292 | 0 | 8 | 7 | 0 | 1 | 0 | 0 | **87.5%** (7/8) |

| Operator | Executed | Killed | Survived | Other |
|---|---|---|---|---|
| `core/AddNot` | 1 | 1 | 0 | 0 |
| `core/ReplaceComparisonOperator` | 7 | 6 | 1 | 0 |

## Session `permissions-run2`

| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |
|---|---|---|---|---|---|---|---|---|---|
| 2581 | 2567 | 0 | 14 | 12 | 0 | 2 | 0 | 0 | **85.7%** (12/14) |

| Operator | Executed | Killed | Survived | Other |
|---|---|---|---|---|
| `core/AddNot` | 1 | 1 | 0 | 0 |
| `core/NumberReplacer` | 1 | 1 | 0 | 0 |
| `core/RemoveDecorator` | 1 | 1 | 0 | 0 |
| `core/ReplaceComparisonOperator` | 4 | 3 | 1 | 0 |
| `core/ReplaceTrueWithFalse` | 1 | 1 | 0 | 0 |
| `sqe/DropPermissionCondition` | 6 | 5 | 1 | 0 |

## Total

Executed 22, killed 19, survived 3, incompetent 0, abnormal 0, pending 0. **Mutation score 86.4% (19/22)** (before equivalent mutants are excluded).

## Surviving mutants

### S01 `validators-run2` line 109, `core/ReplaceComparisonOperator_Eq_Is` (occurrence 0), function F15 validate_translation_text_change

job `6050d995b9014588a9fd67fd798b0026`

```diff
-    if new_target == old_target:
+    if new_target is old_target:
```

### S02 `permissions-run2` line 673, `sqe/DropPermissionCondition` (occurrence 31), function F19 check_can_edit

job `8e102ff358314400b58f99add66b9dba`

```diff
-    if project and not check_enforced_2fa(user, project):
+    if (not check_enforced_2fa(user, project)):
```

### S03 `permissions-run2` line 757, `core/ReplaceComparisonOperator_Gt_NotEq` (occurrence 0), function F19 check_can_edit

job `5138efbfad014054b4d91a47824b19db`

```diff
-        and translation.suggestion_autoaccept > 0
+        and translation.suggestion_autoaccept != 0
```

