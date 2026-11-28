"""Checks of the test-data generator itself (no application needed).

GEN-01 the committed generated/cases.json equals a fresh generation from the committed spec (regeneration is reproducible)
GEN-02 every PATCH case changes at most one input of the valid request (one invalid value per test)
GEN-03 no request carries a body key that the spec does not define (the bug found in run 3)
GEN-04 the hard-limit boundary is derived from the check limit: H = 10 * (N + 100), for N = 20 and N = 30
GEN-05 categorical inputs (state enum, path slugs) get partitions but no numeric BVA
GEN-06 every generated case maps to at least one requirement
"""

import copy
import json
import os

from generate_cases import DEFAULT_OUT, DEFAULT_SPEC, Generator

SPEC = json.load(open(DEFAULT_SPEC, encoding='utf-8'))


def generate(spec=SPEC):
    return Generator(copy.deepcopy(spec)).run()


def test_gen01_committed_cases_are_current():
    committed = json.load(open(DEFAULT_OUT, encoding='utf-8'))['cases']
    assert committed == json.loads(json.dumps(generate())), 'run: python tests/team/api/generate_cases.py'


def test_gen02_one_input_changed_per_case():
    base = SPEC['paths']['/api/units/{id}/']['patch']['x-sqe-valid-request']['body']
    for c in generate():
        if c['method'] == 'PATCH' and c['location'] == 'body':
            body = c['request']['body']
            differing = {k for k in set(base) | set(body) if base.get(k, 'MISSING') != body.get(k, 'MISSING')}
            assert len(differing) <= 1, (c['id'], differing)


def test_gen03_no_undefined_body_keys():
    defined = set(SPEC['paths']['/api/units/{id}/']['patch']['requestBody']['content']['application/json']['schema']['properties'])
    for c in generate():
        assert set(c['request'].get('body', {})) <= defined, c['id']


def test_gen04_hard_limit_follows_check_limit():
    def boundaries(spec):
        return sorted(int(c['partition'].rsplit('=', 1)[1]) for c in generate(spec) if 'length-hard' in c['partition'])
    assert boundaries(SPEC) == [1199, 1200, 1201]
    demo = copy.deepcopy(SPEC)
    demo['paths']['/api/units/{id}/']['patch']['requestBody']['content']['application/json']['schema']['properties']['target']['items']['x-sqe-check-maxLength'] = 30
    assert boundaries(demo) == [1299, 1300, 1301]


def test_gen05_no_numeric_bva_for_categorical_inputs():
    for c in generate():
        if c['input'] in ('state', 'project', 'component', 'language', 'id'):
            assert c['technique'] == 'EP', c['id']


def test_gen06_every_case_has_a_requirement():
    for c in generate():
        assert c['requirement'].startswith('FR-'), c['id']
