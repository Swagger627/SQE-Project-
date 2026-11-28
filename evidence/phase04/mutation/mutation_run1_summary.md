# Mutation testing results (Cosmic Ray 8.9.0)

## Session `validators`

| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |
|---|---|---|---|---|---|---|---|---|---|
| 310 | 219 | 0 | 91 | 83 | 0 | 8 | 0 | 0 | **91.2%** (83/91) |

| Operator | Executed | Killed | Survived | Other |
|---|---|---|---|---|
| `core/AddNot` | 8 | 7 | 1 | 0 |
| `core/ExceptionReplacer` | 1 | 1 | 0 | 0 |
| `core/NumberReplacer` | 4 | 4 | 0 | 0 |
| `core/ReplaceAndWithOr` | 1 | 1 | 0 | 0 |
| `core/ReplaceBinaryOperator` | 22 | 22 | 0 | 0 |
| `core/ReplaceComparisonOperator` | 49 | 42 | 7 | 0 |
| `core/ReplaceOrWithAnd` | 2 | 2 | 0 | 0 |
| `sqe/DropPermissionCondition` | 2 | 2 | 0 | 0 |
| `sqe/HardLimitConfusion` | 2 | 2 | 0 | 0 |

## Session `permissions`

| Generated | Skipped by line filter | Pending | Executed | Killed | Timeout (counted as killed) | Survived | Incompetent | Abnormal | Mutation score |
|---|---|---|---|---|---|---|---|---|---|
| 2581 | 2397 | 0 | 184 | 170 | 0 | 14 | 0 | 0 | **92.4%** (170/184) |

| Operator | Executed | Killed | Survived | Other |
|---|---|---|---|---|
| `core/AddNot` | 40 | 39 | 1 | 0 |
| `core/NumberReplacer` | 2 | 1 | 1 | 0 |
| `core/RemoveDecorator` | 3 | 2 | 1 | 0 |
| `core/ReplaceAndWithOr` | 18 | 18 | 0 | 0 |
| `core/ReplaceBinaryOperator` | 44 | 44 | 0 | 0 |
| `core/ReplaceComparisonOperator` | 21 | 17 | 4 | 0 |
| `core/ReplaceOrWithAnd` | 2 | 2 | 0 | 0 |
| `core/ReplaceTrueWithFalse` | 4 | 3 | 1 | 0 |
| `core/ReplaceUnaryOperator_Delete_Not` | 21 | 21 | 0 | 0 |
| `sqe/DropPermissionCondition` | 29 | 23 | 6 | 0 |

## Total

Executed 275, killed 253, survived 22, incompetent 0, abnormal 0, pending 0. **Mutation score 92.0% (253/275)** (before equivalent mutants are excluded).

## Surviving mutants

### S01 `validators` line 109, `core/ReplaceComparisonOperator_Eq_Lt` (occurrence 0), function F15 validate_translation_text_change

job `351a94133b7d4cb2a3ac490c3db5a096`

```diff
-    if new_target == old_target:
+    if new_target < old_target:
```

### S02 `validators` line 109, `core/ReplaceComparisonOperator_Eq_LtE` (occurrence 0), function F15 validate_translation_text_change

job `99a1e2061b32413fa599be2e3f076761`

```diff
-    if new_target == old_target:
+    if new_target <= old_target:
```

### S03 `validators` line 109, `core/ReplaceComparisonOperator_Eq_Is` (occurrence 0), function F15 validate_translation_text_change

job `d1e057b1dd414884986354ce1d6123f6`

```diff
-    if new_target == old_target:
+    if new_target is old_target:
```

### S04 `validators` line 113, `core/ReplaceComparisonOperator_Gt_NotEq` (occurrence 3), function F15 validate_translation_text_change

job `0cb84f526bfa45749f7be889720a7e2f`

```diff
-    if len(new_target) > len(old_target):
+    if len(new_target) != len(old_target):
```

### S05 `validators` line 119, `core/ReplaceComparisonOperator_Gt_NotEq` (occurrence 4), function F15 validate_translation_text_change

job `d97b4f69457847aaa83c52991ebdff43`

```diff
-    if added or sum(len(normalize_stored_newlines(text)) for text in new_target) > sum(
+    if added or sum(len(normalize_stored_newlines(text)) for text in new_target) != sum(
```

### S06 `validators` line 113, `core/ReplaceComparisonOperator_Gt_Lt` (occurrence 3), function F15 validate_translation_text_change

job `a591b0f4cba549b3b1004517dfffc0eb`

```diff
-    if len(new_target) > len(old_target):
+    if len(new_target) < len(old_target):
```

### S07 `validators` line 113, `core/ReplaceComparisonOperator_Gt_IsNot` (occurrence 3), function F15 validate_translation_text_change

job `4624a4187b11495da8195b6f34b954ab`

```diff
-    if len(new_target) > len(old_target):
+    if len(new_target) is not len(old_target):
```

### S08 `validators` line 82, `core/AddNot` (occurrence 3), function F14 validate_translation_text_length

job `e007ce30ac62483f92a33b643abd374d`

```diff
-    if add_alternative:
+    if not add_alternative:
```

### S09 `permissions` line 668, `sqe/DropPermissionCondition` (occurrence 29), function F19 check_can_edit

job `897084a67cfd4c0693536772e8e4a4c4`

```diff
-    if user.is_authenticated and not user.email:
+    if (not user.email):
```

### S10 `permissions` line 673, `sqe/DropPermissionCondition` (occurrence 31), function F19 check_can_edit

job `2894617533fc46cd836f6d76de773605`

```diff
-    if project and not check_enforced_2fa(user, project):
+    if (not check_enforced_2fa(user, project)):
```

### S11 `permissions` line 713, `sqe/DropPermissionCondition` (occurrence 36), function F19 check_can_edit

job `79935c2575e5440fba34cbc2df619e97`

```diff
-        if component and component.restricted:
+        if (component.restricted):
```

### S12 `permissions` line 751, `sqe/DropPermissionCondition` (occurrence 44), function F19 check_can_edit

job `fde4098625e6440fa066dc89dea595a5`

```diff
-    if is_vote and translation and not translation.suggestion_voting:
+    if is_vote and not translation.suggestion_voting:
```

### S13 `permissions` line 754, `sqe/DropPermissionCondition` (occurrence 46), function F19 check_can_edit

job `ee8efefa99f043d591422786582cc091`

```diff
-        not is_vote
-        and translation
-        and translation.suggestion_voting
-        and translation.suggestion_autoaccept > 0
-        and not check_permission(user, "unit.override", obj)
+        translation and translation.suggestion_voting and translation.suggestion_autoaccept > 0 and not check_permission(user, "unit.override", obj)
```

### S14 `permissions` line 756, `sqe/DropPermissionCondition` (occurrence 48), function F19 check_can_edit

job `a15b05eff6104096969f9803edf3f14b`

```diff
-        not is_vote
-        and translation
-        and translation.suggestion_voting
-        and translation.suggestion_autoaccept > 0
-        and not check_permission(user, "unit.override", obj)
+        not is_vote and translation and translation.suggestion_autoaccept > 0 and not check_permission(user, "unit.override", obj)
```

### S15 `permissions` line 714, `core/ReplaceComparisonOperator_Eq_GtE` (occurrence 9), function F19 check_can_edit

job `1a617cdfd4df4dd6b6d5932534f33fa3`

```diff
-            if permission == "unit.review":
+            if permission >= "unit.review":
```

### S16 `permissions` line 725, `core/ReplaceComparisonOperator_Eq_GtE` (occurrence 10), function F19 check_can_edit

job `a3811a5542fd4d18b9dda03cef0b49af`

```diff
-        if permission == "unit.review":
+        if permission >= "unit.review":
```

### S17 `permissions` line 757, `core/ReplaceComparisonOperator_Gt_NotEq` (occurrence 0), function F19 check_can_edit

job `31e201ac043146758e73747a9ecbbac2`

```diff
-        and translation.suggestion_autoaccept > 0
+        and translation.suggestion_autoaccept != 0
```

### S18 `permissions` line 700, `core/ReplaceComparisonOperator_Is_IsNot` (occurrence 2), function F19 check_can_edit

job `54c78a9d551e4fec965675b3282474e9`

```diff
-    if allow_limited_without_language is None:
+    if allow_limited_without_language is not None:
```

### S19 `permissions` line 700, `core/AddNot` (occurrence 50), function F19 check_can_edit

job `f13751d82e3b44759a76c0e4ef0d71a1`

```diff
-    if allow_limited_without_language is None:
+    if not allow_limited_without_language is None:
```

### S20 `permissions` line 848, `core/ReplaceTrueWithFalse` (occurrence 14), function F18 check_edit_approved

job `aeac9bd78ace4ca2867390fabebeaa9e`

```diff
-            and not check_unit_review(user, "unit.review", obj, skip_enabled=True)
+            and not check_unit_review(user, "unit.review", obj, skip_enabled=False)
```

### S21 `permissions` line 757, `core/NumberReplacer` (occurrence 2), function F19 check_can_edit

job `fb78eb1a2287480ba46347f0e582a1da`

```diff
-        and translation.suggestion_autoaccept > 0
+        and translation.suggestion_autoaccept > 1
```

### S22 `permissions` line 263, `core/RemoveDecorator` (occurrence 4), function F23 check_direct_editing

job `7ea98fd8c54d431585306d86866391e2`

```diff
-
-
-@register_perm("meta:unit.direct_edit")
```

