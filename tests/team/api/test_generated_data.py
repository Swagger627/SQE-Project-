"""API tests parameterised from the generator output (tests/team/api/generated/test_data.json).

Executed operations (none creates a completed build, so no fixture archives are produced):
  build_allocate  every generated EP/BVA case (path id, items, build_line, stock_item, quantity, output)
                  on BO9001; valid -> 201 and the exact allocation read back; invalid -> 400 (404 for the
                  path id) with the error reported at that input and no change to any allocation or stock
  build_finish    every generated case on BO9002 in its PENDING baseline. Such a build can never finish,
                  so these check INPUT validation only: invalid values must produce a format error for that
                  field; valid values must not (they may still meet a business-rule error or the state rule)
Other generated operations (issue, hold, cancel, create-output, complete, read-backs) are generated and
inventoried but not executed in this phase.

Set SQE_GENERATED_FILE to run the same tests from another generated file (constraint-change demo).
"""

import json
import os
from decimal import Decimal

import pytest

import sqe_fixture as fx

GENERATED = os.environ.get('SQE_GENERATED_FILE', 'tests/team/api/generated/test_data.json')
DATA = json.load(open(GENERATED, encoding='utf-8'))
EXECUTED = ('build_allocate', 'build_finish')
FORMAT_ERRORS = ('is not a valid choice', 'Must be a valid boolean', 'may not be null', 'This field is required',
                 'valid integer', 'Incorrect type', 'Expected a list', 'valid number')
KNOWN_DEFECTS = {'invalid-line-of-another-build': 'DC-05: a build line of another build is accepted and allocated to that other build'}


def select(op):
    out = []
    for c in DATA['cases']:
        if c['operation'] != op:
            continue
        marks = []
        if c['partition'] in KNOWN_DEFECTS:
            marks.append(pytest.mark.xfail(strict=True, reason=KNOWN_DEFECTS[c['partition']]))
        out.append(pytest.param(c, id=c['id'].split(':', 1)[1], marks=marks))
    return out


@pytest.fixture(scope='module')
def ids(admin):
    """Map the generator's symbolic references to real ids (once per module; these tests never re-create builds)."""
    fx.restore(admin)
    b1, b2 = fx.get_build(admin, 'BO9001'), fx.get_build(admin, 'BO9002')
    line = lambda b: admin.items(f"/api/build/line/?build={b['pk']}&limit=100")[0]['pk']
    return {'$build:W1': b1['pk'], '$build:W2': b2['pk'], '$line:W1': line(b1), '$line:W2': line(b2),
            '$stock:W1': fx.stock_item(admin, 'W1')['pk'], '$stock:W2': fx.stock_item(admin, 'W2')['pk'],
            '$stock:UNRELATED': fx.unrelated_stock_item(admin)['pk']}


@pytest.fixture
def refs(admin, ids):
    """Restore both fixture builds before each case and check the cached ids are still the fixture's."""
    fx.restore(admin)
    assert fx.get_build(admin, 'BO9001')['pk'] == ids['$build:W1'] and fx.get_build(admin, 'BO9002')['pk'] == ids['$build:W2']
    return ids


def resolve(value, refs):
    if isinstance(value, str) and value in refs:
        return refs[value]
    if isinstance(value, dict):
        return {k: resolve(v, refs) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, refs) for v in value]
    return value


def snapshot(admin, refs):
    """Shared records both W1 and W2 cases could touch (read as admin)."""
    # str() first: the API returns JSON numbers, and Decimal(float) would carry binary rounding error
    items = lambda b: sorted(Decimal(str(i['quantity'])) for i in admin.items(f'/api/build/item/?build={b}&limit=500'))
    stock = lambda s: admin.get(f'/api/stock/{s}/', expect=200)[1]
    s1, s2, su = stock(refs['$stock:W1']), stock(refs['$stock:W2']), stock(refs['$stock:UNRELATED'])
    return {'alloc_W1': items(refs['$build:W1']), 'alloc_W2': items(refs['$build:W2']),
            'stock_W1': (Decimal(str(s1['quantity'])), Decimal(str(s1.get('allocated') or 0))),
            'stock_W2': (Decimal(str(s2['quantity'])), Decimal(str(s2.get('allocated') or 0))),
            'stock_UNRELATED': (Decimal(str(su['quantity'])), Decimal(str(su.get('allocated') or 0))),
            'status_W1': admin.get(f"/api/build/{refs['$build:W1']}/", expect=200)[1]['status'],
            'status_W2': admin.get(f"/api/build/{refs['$build:W2']}/", expect=200)[1]['status']}


def error_at(body, case):
    """Error reported for the case's input: body['items']['0']['quantity'], body['items'], ... or non_field_errors."""
    if not isinstance(body, dict):
        return None
    node = body
    for part in case['input'].replace('[0]', '.0').split('.'):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return body.get('non_field_errors') if case['input'] == 'items' else None
    return node


def url(case, refs):
    path = case['endpoint']
    for k, v in resolve(case['path_params'], refs).items():
        path = path.replace('{' + k + '}', str(v))
    return path


@pytest.mark.parametrize('case', select('build_allocate'))
def test_generated_allocate(case, manager, admin, refs, observe):
    before = snapshot(admin, refs)
    status, body = manager.post(url(case, refs), resolve(case['body'], refs))
    after = snapshot(admin, refs)
    observe(case=case['id'], technique=case['technique'], value=case['value'], omitted=case['omitted'],
            expected=case['expected'], status=status, error=error_at(body, case) if status >= 400 else None,
            alloc_W1=[str(q) for q in after['alloc_W1']], stock_W1=[str(x) for x in after['stock_W1']])
    if case['expected'] == 'valid':
        sent = resolve(case['body'], refs)['items'][0]['quantity']
        assert status == 201, body
        assert after['alloc_W1'] == [Decimal(str(sent))], 'exactly the requested quantity is allocated to BO9001'
        assert after['stock_W1'] == (Decimal('100'), Decimal(str(sent))), 'stock reserved, not consumed'
        assert after['alloc_W2'] == before['alloc_W2'] and after['stock_UNRELATED'] == before['stock_UNRELATED']
    else:
        expected_status = 404 if case['location'] == 'path' else 400
        assert status == expected_status, body
        if expected_status == 400:
            assert error_at(body, case), f'error not reported at {case["input"]}: {body}'
        assert after == before, 'a rejected request changes no allocation, stock or status'


@pytest.mark.parametrize('case', select('build_finish'))
def test_generated_finish_input_validation(case, manager, admin, refs, observe):
    before = snapshot(admin, refs)
    assert before['status_W2'] == fx.PENDING
    status, body = manager.post(url(case, refs), resolve(case['body'], refs))
    after = snapshot(admin, refs)
    err = error_at(body, case) if case['location'] == 'body' else None
    observe(case=case['id'], value=case['value'], omitted=case['omitted'], expected=case['expected'], status=status, error=err)
    assert after == before, 'a PENDING build cannot finish: nothing may change'
    if case['location'] == 'path':
        # valid id: the request reaches the serializer (400, PENDING build); unknown or non-integer id: 404
        assert status == (400 if case['expected'] == 'valid' else 404), body
        return
    assert status == 400, body
    is_format_error = bool(err) and any(m in json.dumps(err) for m in FORMAT_ERRORS)
    if case['expected'] == 'invalid':
        assert is_format_error, f'expected a format error for {case["input"]}: {body}'
    else:
        assert not is_format_error, f'valid value rejected as malformed: {body}'
