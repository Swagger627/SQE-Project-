"""Checks of the test-data generator itself (no HTTP; runs in milliseconds).

GEN-01 reads the supplied specification          GEN-05 valid and invalid classes are distinguishable
GEN-02 identical inputs give identical output     GEN-06 decimal boundaries are exact
GEN-03 boundaries move when constraints change    GEN-07 unsupported features are reported
GEN-04 required vs optional fields handled        GEN-08 case ids are unique
GEN-09 the committed generated file is current (regenerating from the committed spec reproduces it)
"""

import copy
import json

import pytest

import generate_test_data as gen

SPEC = json.load(open(gen.DEFAULTS['spec'], encoding='utf-8'))
CTX = json.load(open(gen.DEFAULTS['context'], encoding='utf-8'))


def cases(data, op, inp):
    return {c['partition']: c for c in data['cases'] if c['operation'] == op and c['input'] == inp}


def test_gen_01_reads_the_specification():
    data = gen.generate(SPEC, CTX)
    ops = {c['operation'] for c in data['cases']}
    assert {'build_allocate', 'build_finish', 'build_create_output', 'build_complete_outputs', 'build_cancel'} <= ops
    assert data['spec_version'] == SPEC['info']['version']


def test_gen_02_deterministic():
    a, b = gen.generate(SPEC, CTX), gen.generate(copy.deepcopy(SPEC), copy.deepcopy(CTX))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_gen_03_boundaries_follow_constraints():
    spec = copy.deepcopy(SPEC)
    spec['components']['schemas']['BuildAllocationItem']['properties']['quantity']['multipleOf'] = 0.01
    ctx = copy.deepcopy(CTX)
    ctx['runtime']['available_quantity'] = '40'
    q = cases(gen.generate(spec, ctx), 'build_allocate', 'items[0].quantity')
    assert (q['lower-above']['value'], q['upper-below']['value'], q['upper-at']['value'], q['upper-above']['value']) == \
           ('0.01', '39.99', '40.00', '40.01')


def test_gen_04_required_and_optional():
    data = gen.generate(SPEC, CTX)
    assert cases(data, 'build_allocate', 'items[0].quantity')['omitted']['expected'] == 'invalid'    # required
    assert cases(data, 'build_allocate', 'items[0].output')['omitted']['expected'] == 'valid'         # optional
    assert cases(data, 'build_allocate', 'items[0].output')['null']['expected'] == 'valid'            # nullable
    omitted = cases(data, 'build_allocate', 'items[0].quantity')['omitted']
    assert omitted['omitted'] and 'quantity' not in omitted['body']['items'][0]


def test_gen_05_valid_and_invalid_classes_distinct_and_single_fault():
    data = gen.generate(SPEC, CTX)
    base = cases(data, 'build_allocate', 'items[0].quantity')['valid-representative']['body']
    for c in data['cases']:
        assert c['expected'] in ('valid', 'invalid')
    for c in cases(data, 'build_allocate', 'items[0].stock_item').values():
        item, base_item = c['body']['items'][0], base['items'][0]
        assert {k for k in set(item) | set(base_item) if item.get(k) != base_item.get(k) and k != 'quantity'} <= {'stock_item'}


def test_gen_06_decimal_boundaries_exact():
    q = cases(gen.generate(SPEC, CTX), 'build_allocate', 'items[0].quantity')
    assert [q[k]['value'] for k in ('lower-below', 'lower-at', 'lower-above', 'upper-below', 'upper-at', 'upper-above')] == \
           ['-0.00001', '0.00000', '0.00001', '99.99999', '100.00000', '100.00001']
    assert [q[k]['expected'] for k in ('lower-below', 'lower-at', 'lower-above', 'upper-below', 'upper-at', 'upper-above')] == \
           ['invalid', 'invalid', 'valid', 'valid', 'valid', 'invalid']
    assert q['invalid-too-many-decimal-places']['value'] == '50.000001'


@pytest.mark.parametrize('mutation, message', [
    (lambda s: s['components']['schemas']['BuildFinish']['properties']['accept_incomplete'].update({'pattern': '^x$'}), 'unsupported schema keyword'),
    (lambda s: s['components']['schemas']['BuildFinish']['properties']['accept_incomplete'].update({'type': 'file'}), 'unsupported or missing type'),
    (lambda s: s['components']['schemas']['BuildAllocationItem']['properties']['quantity'].pop('multipleOf'), 'needs multipleOf'),
])
def test_gen_07_unsupported_features_reported(mutation, message):
    spec = copy.deepcopy(SPEC)
    mutation(spec)
    with pytest.raises(gen.UnsupportedSchema, match=message):
        gen.generate(spec, CTX)


def test_gen_08_case_ids_unique():
    ids = [c['id'] for c in gen.generate(SPEC, CTX)['cases']]
    assert len(ids) == len(set(ids))


def test_gen_09_committed_generated_file_is_current():
    committed = json.load(open(gen.DEFAULTS['out'], encoding='utf-8'))
    assert committed == json.loads(json.dumps(gen.generate(SPEC, CTX))), 'run generate_test_data.py after changing the spec'
