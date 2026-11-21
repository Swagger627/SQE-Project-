"""Initial W1 API tests: allocate stock to build order BO9001 (fixture: 10 required, stock 100).

Test IDs, requirements, rules and risks: docs/traceability.md.
API-W1-01  manager can read the build                          FR-06
API-W1-02  viewer can read the build                           FR-06
API-W1-03  viewer cannot allocate; nothing changes             FR-06  (PR-05)
API-W1-04  manager allocates a valid quantity                  FR-01  (PR-08)
API-W1-05  zero quantity rejected; nothing changes             FR-02  BR-01 (PR-02)
API-W1-06  quantity above available stock rejected             FR-03  BR-01 (PR-02)
API-W1-07  allocation persisted and read back                  FR-01  (PR-06, PR-08)
API-W1-08  repeated allocation behaviour recorded              FR-01  (PR-06, DC-03)
"""

from conftest import allocate

PENDING = 10


def item_errors(body, index=0):
    """DRF reports per-item errors of a list field as an object keyed by the item index as a string."""
    return body['items'][str(index)]


BASELINE ={'line_required': 10.0, 'line_allocated': 0.0, 'allocation_records': [],
            'stock_quantity': 100.0, 'stock_allocated': 0.0}


def test_api_w1_01_manager_can_read_build(manager, w1, observe):
    status, body = manager.get(f"/api/build/{w1['build']}/")
    observe(method='GET', path='/api/build/{BO9001}/', actor='sqe_manager', status=status,
            body={k: body.get(k) for k in ('reference', 'status', 'quantity')} if body else None)
    assert status == 200
    assert body['reference'] == 'BO9001'
    assert body['status'] == PENDING
    assert float(body['quantity']) == 5


def test_api_w1_02_viewer_can_read_build(viewer, w1, observe):
    status, body = viewer.get(f"/api/build/{w1['build']}/")
    observe(method='GET', path='/api/build/{BO9001}/', actor='sqe_viewer', status=status,
            body={k: body.get(k) for k in ('reference', 'status')} if body else None)
    assert status == 200
    assert body['reference'] == 'BO9001'


def test_api_w1_03_viewer_cannot_allocate(viewer, w1, readback, observe):
    payload, status, body = allocate(viewer, w1, 4)
    after = readback(w1)
    observe(method='POST', path='/api/build/{BO9001}/allocate/', actor='sqe_viewer', payload=payload,
            status=status, body=body, readback=after)
    assert status == 403
    assert after == BASELINE, 'a refused request must not change the shared records'


def test_api_w1_04_manager_allocates_valid_quantity(manager, w1, observe):
    payload, status, body = allocate(manager, w1, 4)
    observe(method='POST', path='/api/build/{BO9001}/allocate/', actor='sqe_manager', payload=payload,
            status=status, body=body)
    assert status == 201
    item = body['items'][0]
    assert item['build_line'] == w1['line']
    assert item['stock_item'] == w1['stock']
    assert float(item['quantity']) == 4


def test_api_w1_05_zero_quantity_rejected(manager, w1, readback, observe):
    payload, status, body = allocate(manager, w1, 0)
    after = readback(w1)
    observe(method='POST', path='/api/build/{BO9001}/allocate/', actor='sqe_manager', payload=payload,
            status=status, body=body, readback=after)
    assert status == 400
    assert item_errors(body)['quantity'] == ['Quantity must be greater than zero']
    assert after == BASELINE


def test_api_w1_06_quantity_above_available_rejected(manager, w1, readback, observe):
    payload, status, body = allocate(manager, w1, w1['available'] + 1)
    after = readback(w1)
    observe(method='POST', path='/api/build/{BO9001}/allocate/', actor='sqe_manager', payload=payload,
            status=status, body=body, readback=after)
    assert status == 400
    assert item_errors(body)['quantity'] == ['Available quantity (100) exceeded']
    assert after == BASELINE


def test_api_w1_07_allocation_persisted_and_read_back(manager, w1, readback, observe):
    payload, status, body = allocate(manager, w1, 4)
    after = readback(w1)
    observe(method='POST', path='/api/build/{BO9001}/allocate/', actor='sqe_manager', payload=payload,
            status=status, readback=after)
    assert status == 201
    assert after['allocation_records'] == [{'stock_item': w1['stock'], 'quantity': 4.0}]
    assert after['line_allocated'] == 4.0
    # Allocation reserves stock; it is consumed only when the build is finished (W2).
    assert after['stock_quantity'] == 100.0
    assert after['stock_allocated'] == 4.0


def test_api_w1_08_repeated_allocation_behaviour(manager, w1, readback, observe):
    """Characterisation test: records what the pinned version does with repeated identical requests.

    Source (build/models.py L1604-1612) merges an allocation for the same (line, stock item, output)
    into the existing record. Over-allocation above the required 10 is accepted at allocation time and
    handled when the build is finished (BR-04). No idempotency requirement is assumed.
    """
    results = []
    for _ in range(3):
        payload, status, body = allocate(manager, w1, 4)
        results.append({'status': status, 'readback': readback(w1)})
    observe(method='POST x3', path='/api/build/{BO9001}/allocate/', actor='sqe_manager', payload=payload, results=results)

    assert [r['status'] for r in results] == [201, 201, 201]
    final = results[-1]['readback']
    assert final['allocation_records'] == [{'stock_item': w1['stock'], 'quantity': 12.0}], 'one merged record, no duplicates'
    assert final['line_allocated'] == 12.0 and final['line_required'] == 10.0, 'over-allocation (12 > 10) accepted'
    assert final['stock_quantity'] == 100.0 and final['stock_allocated'] == 12.0
