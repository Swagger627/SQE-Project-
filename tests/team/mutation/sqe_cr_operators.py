"""Two custom Cosmic Ray mutation operators based on the business rules (registered as provider "sqe").

CMO-1  HardLimitConfusion (BR-01 length thresholds)
       Finds the hard-limit formula `10 * (<n> + 100)` and replaces it with a plausible wrong threshold:
         occurrence 0: `<n>`            (the hard limit H collapses onto the quality-check limit N)
         occurrence 1: `<n> + 100`      (the factor 10 is forgotten)
       A missed mutant here means a too-long or too-short text would be accepted or refused wrongly.

CMO-2  DropPermissionCondition (BR-02 / BR-03 permission decisions)
       For every `a and b [and c ...]` chain, removes one operand: a permission rule that forgets one of its
       conditions, e.g. `unit.approved and obj.enable_review and not check_unit_review(...)` without the review
       check (BR-03) or without `obj.enable_review` (BR-02 condition A). One mutant per operand.

Both operators work on Cosmic Ray's parso syntax tree, like the built-in operators. Their mutation_positions /
mutate pair is checked by tests/team/mutation/test_operators.py, which applies them to the real source text.
"""

import parso
from cosmic_ray.operators.operator import Example, Operator


def _is_hard_limit(node):
    """`10 * (<expr> + 100)` as a parso `term` node."""
    if node.type != 'term' or len(node.children) != 3:
        return False
    left, op, right = node.children
    if left.type != 'number' or left.value != '10' or op.value != '*' or right.type != 'atom':
        return False
    inner = right.children[1] if len(right.children) == 3 else None
    return (inner is not None and inner.type == 'arith_expr' and len(inner.children) == 3
            and inner.children[1].value == '+' and inner.children[2].type == 'number' and inner.children[2].value == '100')


class HardLimitConfusion(Operator):
    """CMO-1: H = 10 * (N + 100) replaced by N, or by N + 100."""

    VARIANTS = 2

    def mutation_positions(self, node):
        if _is_hard_limit(node):
            for _ in range(self.VARIANTS):
                yield (node.start_pos, node.end_pos)

    def mutate(self, node, index):
        inner = node.children[2].children[1]
        n_code = inner.children[0].get_code().strip()
        code = n_code if index == 0 else f'{n_code} + 100'
        new = parso.parse(code).children[0]
        if new.type == 'simple_stmt':
            new = new.children[0]
        new.get_first_leaf().prefix = node.get_first_leaf().prefix  # keep the original leading whitespace
        return new

    @classmethod
    def examples(cls):
        return (Example('x = 10 * (n + 100)', 'x = n', occurrence=0),
                Example('x = 10 * (n + 100)', 'x = n + 100', occurrence=1))


class DropPermissionCondition(Operator):
    """CMO-2: remove one operand of an `and` chain."""

    def mutation_positions(self, node):
        if node.type == 'and_test':
            for operand in node.children[::2]:
                yield (operand.start_pos, operand.end_pos)

    def mutate(self, node, index):
        operands = node.children[::2]
        kept = [op for i, op in enumerate(operands) if i != index]
        code = ' and '.join(op.get_code().strip() for op in kept)
        if len(kept) == 1:
            code = f'({code})'
        new = parso.parse(code).children[0]
        if new.type == 'simple_stmt':
            new = new.children[0]
        new.get_first_leaf().prefix = node.get_first_leaf().prefix  # keep the original leading whitespace
        return new

    @classmethod
    def examples(cls):
        return (Example('if a and b and not c: pass', 'if b and not c: pass', occurrence=0),
                Example('if a and b and not c: pass', 'if a and not c: pass', occurrence=1),
                Example('if a and b and not c: pass', 'if a and b: pass', occurrence=2))


class OperatorProvider:
    """Cosmic Ray operator provider "sqe" (entry point cosmic_ray.operator_providers)."""

    _OPERATORS = {'HardLimitConfusion': HardLimitConfusion, 'DropPermissionCondition': DropPermissionCondition}

    def __iter__(self):
        return iter(self._OPERATORS)

    def __getitem__(self, name):
        return self._OPERATORS[name]
