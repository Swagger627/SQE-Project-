# Mutation testing results (Cosmic Ray 8.9.0)

## Session `validators-run3`

| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |
|---|---|---|---|---|---|---|---|---|---|
| 310 | 302 | 0 | 8 | 7 | 0 | 1 | 0 | 0 | **87.5%** (7/8) |

| Operator | Executed | Killed | Survived | Other |
|---|---|---|---|---|
| `core/AddNot` | 1 | 1 | 0 | 0 |
| `core/ReplaceComparisonOperator` | 7 | 6 | 1 | 0 |

## Session `permissions-run3`

| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |
|---|---|---|---|---|---|---|---|---|---|
| 2581 | 2567 | 0 | 14 | 11 | 0 | 3 | 0 | 0 | **78.6%** (11/14) |

| Operator | Executed | Killed | Survived | Other |
|---|---|---|---|---|
| `core/AddNot` | 1 | 1 | 0 | 0 |
| `core/NumberReplacer` | 1 | 1 | 0 | 0 |
| `core/RemoveDecorator` | 1 | 1 | 0 | 0 |
| `core/ReplaceComparisonOperator` | 4 | 3 | 1 | 0 |
| `core/ReplaceTrueWithFalse` | 1 | 1 | 0 | 0 |
| `sqe/DropPermissionCondition` | 6 | 4 | 2 | 0 |

## Total

Executed 22, killed 18, survived 4, incompetent 0, abnormal 0, pending 0. **Mutation score 81.8% (18/22)** (before equivalent mutants are excluded).

## Surviving mutants

### S01 `validators-run3` line 109, `core/ReplaceComparisonOperator_Eq_Is` (occurrence 0), function F15 validate_translation_text_change

job `1961d93053864a3cbca256f5501bc64c`

```diff
-    if new_target == old_target:
+    if new_target is old_target:
```

### S02 `permissions-run3` line 673, `sqe/DropPermissionCondition` (occurrence 31), function F19 check_can_edit

job `cf03256208a8426f8ebe4b386335da63`

```diff
-    if project and not check_enforced_2fa(user, project):
+    if (not check_enforced_2fa(user, project)):
```

### S03 `permissions-run3` line 756, `sqe/DropPermissionCondition` (occurrence 48), function F19 check_can_edit

job `26f95d2e4939468ebce9628b655dcf3b`

```diff
-        not is_vote
-        and translation
-        and translation.suggestion_voting
-        and translation.suggestion_autoaccept > 0
-        and not check_permission(user, "unit.override", obj)
+        not is_vote and translation and translation.suggestion_autoaccept > 0 and not check_permission(user, "unit.override", obj)
```

### S04 `permissions-run3` line 757, `core/ReplaceComparisonOperator_Gt_NotEq` (occurrence 0), function F19 check_can_edit

job `f51a9586a2ad499da959dee2736ef0d0`

```diff
-        and translation.suggestion_autoaccept > 0
+        and translation.suggestion_autoaccept != 0
```

