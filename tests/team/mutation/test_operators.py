"""Self-test of the custom operators (no database). Proves that Cosmic Ray loads them and that they mutate the real
pinned source as intended, before any mutation run counts them.

    PYTHONPATH=tests/team/mutation python -m pytest -p no:django tests/team/mutation/test_operators.py
"""

import os

import cosmic_ray.plugins
from cosmic_ray.ast import get_ast_from_path
from cosmic_ray.mutating import mutate_code

from sqe_cr_operators import DropPermissionCondition, HardLimitConfusion

SRC = os.environ.get('SQE_MUT_SRC', os.path.join(os.path.dirname(__file__), '..', '..', '..', 'upstream', 'weblate', 'weblate'))


def test_cosmic_ray_discovers_the_sqe_provider():
    names = cosmic_ray.plugins.operator_names()
    assert 'sqe/HardLimitConfusion' in names and 'sqe/DropPermissionCondition' in names


def test_examples():
    for op in (HardLimitConfusion, DropPermissionCondition):
        for ex in op.examples():
            assert mutate_code(ex.pre_mutation_code, op(), ex.occurrence) == ex.post_mutation_code, (op.__name__, ex)


def mutants(path, op):
    code = open(path, encoding='utf-8').read()
    out, i = [], 0
    while (m := mutate_code(code, op(), i)) is not None:
        out.append(m)
        i += 1
    return code, out


def changed_lines(code, mutant):
    return [(a, b) for a, b in zip(code.splitlines(), mutant.splitlines()) if a != b]


def test_cmo1_hits_the_hard_limit_formula_in_f13():
    code, ms = mutants(os.path.join(SRC, 'trans', 'validators.py'), HardLimitConfusion)
    diffs = [d for m in ms for d in changed_lines(code, m)]
    # two formulas in the module, 2 variants each: the module constant MAX_NEW_TEXT_LENGTH (L29, outside the
    # line filter, so skipped in the run) and F13's return statement (L66, inside the filter)
    assert len(ms) == 4
    assert ('    return 10 * (max_length + 100)', '    return max_length') in diffs
    assert ('    return 10 * (max_length + 100)', '    return max_length + 100') in diffs
    assert ('MAX_NEW_TEXT_LENGTH = 10 * (DEFAULT_TRANSLATION_MAX_LENGTH + 100)',
            'MAX_NEW_TEXT_LENGTH = DEFAULT_TRANSLATION_MAX_LENGTH') in diffs


def test_cmo2_drops_each_br03_condition_in_f18():
    code, ms = mutants(os.path.join(SRC, 'auth', 'permissions.py'), DropPermissionCondition)
    joined = ['\n'.join(b for _, b in changed_lines(code, m)) for m in ms]
    # the three BR-03 conditions (F18 L845-849) each appear as a separate mutant
    assert any('unit.approved' not in j and 'obj.enable_review' in j and 'check_unit_review' in j for j in joined)
    assert any('unit.approved' in j and 'obj.enable_review' not in j for j in joined)
    for m in ms:  # every mutant is valid Python
        compile(m, 'permissions.py', 'exec')
    assert len(ms) >= 20


def test_mutated_module_still_parses_for_every_cmo1_and_cmo2_position():
    for path, op in ((os.path.join(SRC, 'trans', 'validators.py'), HardLimitConfusion),
                     (os.path.join(SRC, 'auth', 'permissions.py'), DropPermissionCondition)):
        _, ms = mutants(path, op)
        for m in ms:
            compile(m, path, 'exec')
        assert get_ast_from_path  # imported API is available
