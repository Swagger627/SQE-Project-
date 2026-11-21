"""Shared fixtures for the W1 API tests.

Every test starts from the fixture baseline: sqe_fixture.restore() runs before each test, removing
BO9001 allocations and re-counting the SQE-W1 stock to 100. Observations (no credentials) are
appended to out/api/observations.jsonl as evidence.
"""

import json
import os
import time

import pytest

import sqe_fixture as fx

OBS_FILE = os.environ.get('SQE_OBS_FILE', 'out/api/observations.jsonl')


@pytest.fixture(scope='session')
def admin():
    return fx.admin()


@pytest.fixture(scope='session')
def manager():
    return fx.user_client('sqe_manager')


@pytest.fixture(scope='session')
def viewer():
    return fx.user_client('sqe_viewer')


@pytest.fixture
def w1(admin):
    """Restore the W1 fixture, then return the ids the tests need."""
    fx.restore(admin, keys=('W1',))
    build = fx.get_build(admin, fx.BUILDS['W1'][0])
    line = admin.items(f"/api/build/line/?build={build['pk']}&limit=100")[0]
    stock = fx.stock_item(admin, 'W1')
    return {'build': build['pk'], 'line': line['pk'], 'stock': stock['pk'], 'available': float(stock['quantity'])}


@pytest.fixture
def readback(admin):
    """Read the shared records of BO9001 back through the API (as admin, independent of the actor)."""
    def _read(ids):
        line = admin.get(f"/api/build/line/{ids['line']}/", expect=200)[1]
        items = admin.items(f"/api/build/item/?build={ids['build']}&limit=500")
        stock = admin.get(f"/api/stock/{ids['stock']}/", expect=200)[1]
        return {
            'line_required': float(line['quantity']), 'line_allocated': float(line['allocated']),
            'allocation_records': [{'stock_item': i['stock_item'], 'quantity': float(i['quantity'])} for i in items],
            'stock_quantity': float(stock['quantity']), 'stock_allocated': float(stock.get('allocated') or 0),
        }
    return _read


@pytest.fixture
def observe(request):
    """Record what a test sent and saw (method, path, payload, status, body excerpt, read-back)."""
    entries = []
    def _obs(**data):
        entries.append(data)
    yield _obs
    os.makedirs(os.path.dirname(OBS_FILE), exist_ok=True)
    with open(OBS_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'test': request.node.nodeid, 'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                            'observations': entries}) + '\n')


def allocate(client, ids, quantity):
    payload = {'items': [{'build_line': ids['line'], 'stock_item': ids['stock'], 'quantity': quantity}]}
    status, body = client.post(f"/api/build/{ids['build']}/allocate/", payload)
    return payload, status, body


# ------------------------------------------------------------------ W2 (BO9002, stock batch SQE-W2)
PRODUCTION, ON_HOLD = 20, 25


@pytest.fixture
def w2(admin):
    """Restore the W2 fixture (BO9002 PENDING, 10 required, SQE-W2 stock 100), then return its ids."""
    fx.restore(admin, keys=('W2',))
    build = fx.get_build(admin, fx.BUILDS['W2'][0])
    line = admin.items(f"/api/build/line/?build={build['pk']}&limit=100")[0]
    stock = fx.stock_item(admin, 'W2')
    loc = [l for l in admin.items(f'/api/stock/location/?name={fx.LOCATION}&limit=100') if l['name'] == fx.LOCATION][0]
    return {'build': build['pk'], 'line': line['pk'], 'stock': stock['pk'], 'location': loc['pk']}


@pytest.fixture
def read_w2(admin):
    """Read back every shared record W2 touches (as admin, independent of the acting role)."""
    def _read(ids):
        b = admin.get(f"/api/build/{ids['build']}/", expect=200)[1]
        line = admin.get(f"/api/build/line/{ids['line']}/", expect=200)[1]
        items = admin.items(f"/api/build/item/?build={ids['build']}&limit=500")
        stock = admin.get(f"/api/stock/{ids['stock']}/", expect=200)[1]
        outputs = admin.items(f"/api/stock/?build={ids['build']}&limit=500")
        return {
            'status': b['status'], 'completed': float(b['completed']),
            'line_required': float(line['quantity']), 'line_allocated': float(line['allocated']),
            'line_consumed': float(line.get('consumed') or 0),
            'allocation_records': [float(i['quantity']) for i in items],
            'stock_quantity': float(stock['quantity']), 'stock_allocated': float(stock.get('allocated') or 0),
            'outputs': [{'quantity': float(o['quantity']), 'is_building': o['is_building'], 'in_stock': o['in_stock'],
                         'location': o['location']} for o in sorted(outputs, key=lambda o: o['pk'])],
        }
    return _read


def build_status(admin, ids):
    return admin.get(f"/api/build/{ids['build']}/", expect=200)[1]['status']


def issue(client, admin, ids):
    status, body = client.post(f"/api/build/{ids['build']}/issue/", {})
    if status == 201:
        fx.wait_until(lambda: build_status(admin, ids) == PRODUCTION, 'status PRODUCTION after issue')
    return status, body


def create_output(client, ids, quantity=5):
    status, body = client.post(f"/api/build/{ids['build']}/create-output/", {'quantity': quantity})
    return status, body, (body[0]['pk'] if status == 201 else None)


def complete_output(client, admin, ids, output_pk):
    """POST complete/ only queues a background task; wait until the output is really completed."""
    status, body = client.post(f"/api/build/{ids['build']}/complete/", {'outputs': [{'output': output_pk}], 'location': ids['location']})
    if status in (200, 201):
        fx.wait_until(lambda: not admin.get(f'/api/stock/{output_pk}/', expect=200)[1]['is_building'], 'output completed by worker')
    return status, body


def finish(client, admin, ids, payload=None):
    """POST finish/ is accepted before the deferred COMPLETE status is set; wait for it if accepted."""
    status, body = client.post(f"/api/build/{ids['build']}/finish/", payload or {})
    if status == 201:
        fx.wait_until(lambda: build_status(admin, ids) == fx.COMPLETE, 'status COMPLETE after finish')
    return status, body


def prepare_for_finish(manager, admin, ids, allocate_qty):
    """W1 then W2 up to (not including) finish: allocate, issue, create and complete one output of 5."""
    assert allocate(manager, ids, allocate_qty)[1] == 201
    assert issue(manager, admin, ids)[0] == 201
    status, _, out = create_output(manager, ids)
    assert status == 201
    assert complete_output(manager, admin, ids, out)[0] in (200, 201)
    return out
