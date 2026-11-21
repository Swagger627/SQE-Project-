"""W2 API integration tests: complete build outputs and finish BO9002 (5 assemblies, 2 components each,
10 required; stock batch SQE-W2 = 100). W2 consumes the allocations created by W1 (the shared record).

Asynchronous steps are verified by bounded polling of the resulting state (conftest helpers): an HTTP 200
or 201 from complete/ or finish/ only means the request was accepted. Requests that could conflict
(finish, cancel, hold) are never overlapped (see DC-01; the race test belongs to Student 1).

API-W2-01  happy path: allocate 10, issue, create and complete output, finish, then read back  FR-07, FR-11, FR-12
API-W2-02  repeated finish after confirmed completion is rejected; nothing changes               FR-11 (PR-06)
API-W2-03  finish from PENDING is rejected (field checks run before the state check)            FR-08, BR-03
API-W2-04  finish with an output still in production is rejected                               FR-08
API-W2-05  partial allocation: rejected without accept_unallocated, accepted with it            FR-09, BR-02
API-W2-06  over-allocation: rejected by default, then finished with "trim"                       FR-10, BR-04
API-W2-07  over-allocation finished with "accept" consumes the whole allocation                 FR-10, BR-04
API-W2-R1  viewer cannot create a build, issue, create/complete output, finish, hold, cancel, delete  FR-06, FR-12 (PR-05)
API-W2-R2  manager can hold and cancel, but cannot delete (no build delete permission)          FR-12 (PR-05)
API-W2-R3  manager can create a build (test-setup action; record removed again)                FR-06 (PR-05)
"""

import sqe_fixture as fx
from conftest import (PRODUCTION, ON_HOLD, allocate, build_status, complete_output, create_output, finish,
                      issue, prepare_for_finish)

PENDING, CANCELLED, COMPLETE = fx.PENDING, fx.CANCELLED, fx.COMPLETE


def test_api_w2_01_happy_path_consumes_exactly_the_allocation(manager, admin, w2, read_w2, observe):
    start = read_w2(w2)
    assert start['stock_quantity'] == 100.0 and start['allocation_records'] == [] and start['status'] == PENDING

    _, status, _ = allocate(manager, w2, 10)
    after_alloc = read_w2(w2)
    assert status == 201
    assert after_alloc['allocation_records'] == [10.0]
    assert after_alloc['line_allocated'] == after_alloc['line_required'] == 10.0
    assert after_alloc['stock_quantity'] == 100.0 and after_alloc['stock_allocated'] == 10.0

    s_issue, _ = issue(manager, admin, w2)
    assert s_issue == 201 and build_status(admin, w2) == PRODUCTION

    s_out, body_out, out = create_output(manager, w2)
    assert s_out == 201 and body_out[0]['is_building'] is True and float(body_out[0]['quantity']) == 5

    s_cmp, body_cmp = complete_output(manager, admin, w2, out)
    before_finish = read_w2(w2)
    assert s_cmp == 200 and 'task_id' in body_cmp
    assert before_finish['completed'] == 5.0
    assert before_finish['outputs'] == [{'quantity': 5.0, 'is_building': False, 'in_stock': True, 'location': w2['location']}]
    assert before_finish['allocation_records'] == [10.0] and before_finish['stock_quantity'] == 100.0, 'completing an output does not consume untracked stock'

    s_fin, body_fin = finish(manager, admin, w2)
    final = read_w2(w2)
    observe(steps={'allocate': status, 'issue': s_issue, 'create_output': s_out, 'complete': s_cmp,
                   'complete_body': {k: body_cmp.get(k) for k in ('pending', 'complete', 'success', 'http_status')},
                   'finish': s_fin, 'finish_body': body_fin},
            start=start, after_allocate=after_alloc, before_finish=before_finish, final=final)
    assert s_fin == 201
    assert final['status'] == COMPLETE
    assert final['stock_quantity'] == 90.0, 'exactly the allocated 10 consumed'
    assert final['stock_allocated'] == 0.0
    assert final['allocation_records'] == [], 'allocations removed after consumption'
    assert final['outputs'] == [{'quantity': 5.0, 'is_building': False, 'in_stock': True, 'location': w2['location']}]
    assert final['completed'] == 5.0


def test_api_w2_02_repeated_finish_after_completion_rejected(manager, admin, w2, read_w2, observe):
    prepare_for_finish(manager, admin, w2, 10)
    assert finish(manager, admin, w2)[0] == 201
    completed = read_w2(w2)

    status, body = manager.post(f"/api/build/{w2['build']}/finish/", {})
    after = read_w2(w2)
    observe(request='second finish/ after COMPLETE', status=status, body=body, before=completed, after=after)
    assert status == 400
    assert body == {'non_field_errors': ['Build order must be in production state']}
    assert after == completed, 'no second consumption or other change'


def test_api_w2_03_finish_from_pending_rejected(manager, admin, w2, read_w2, observe):
    assert allocate(manager, w2, 10)[1] == 201
    before = read_w2(w2)

    s1, b1 = manager.post(f"/api/build/{w2['build']}/finish/", {})
    s2, b2 = manager.post(f"/api/build/{w2['build']}/finish/", {'accept_incomplete': True})
    after = read_w2(w2)
    observe(first={'payload': {}, 'status': s1, 'body': b1},
            second={'payload': {'accept_incomplete': True}, 'status': s2, 'body': b2}, before=before, after=after)
    # Field validators run first: with nothing completed, accept_incomplete is required (serializers.py L776-783).
    assert s1 == 400 and b1 == {'accept_incomplete': ['Required build quantity has not been completed']}
    # With that accepted, the state rule applies (serializers.py L795).
    assert s2 == 400 and b2 == {'non_field_errors': ['Build order must be in production state']}
    assert after == before and after['status'] == PENDING


def test_api_w2_04_finish_with_incomplete_output_rejected(manager, admin, w2, read_w2, observe):
    assert allocate(manager, w2, 10)[1] == 201
    assert issue(manager, admin, w2)[0] == 201
    assert create_output(manager, w2)[0] == 201
    before = read_w2(w2)

    status, body = manager.post(f"/api/build/{w2['build']}/finish/", {'accept_incomplete': True})
    after = read_w2(w2)
    observe(payload={'accept_incomplete': True}, status=status, body=body, before=before, after=after)
    assert status == 400 and body == {'non_field_errors': ['Build order has incomplete outputs']}
    assert after == before
    assert after['outputs'][0]['is_building'] is True and after['stock_quantity'] == 100.0


def test_api_w2_05_partial_allocation_needs_accept_unallocated(manager, admin, w2, read_w2, observe):
    prepare_for_finish(manager, admin, w2, 6)
    before = read_w2(w2)
    assert before['line_allocated'] == 6.0 and before['line_required'] == 10.0

    s1, b1 = manager.post(f"/api/build/{w2['build']}/finish/", {})
    after_reject = read_w2(w2)
    s2, b2 = finish(manager, admin, w2, {'accept_unallocated': True})
    final = read_w2(w2)
    observe(reject={'status': s1, 'body': b1}, after_reject=after_reject, accept={'status': s2, 'body': b2}, final=final)
    assert s1 == 400 and b1 == {'accept_unallocated': ['Required stock has not been fully allocated']}
    assert after_reject == before, 'rejected finish changes nothing'
    assert s2 == 201 and final['status'] == COMPLETE
    assert final['stock_quantity'] == 94.0, 'only the 6 allocated are consumed'
    assert final['allocation_records'] == []


def test_api_w2_06_overallocation_rejected_then_trimmed(manager, admin, w2, read_w2, observe):
    prepare_for_finish(manager, admin, w2, 12)
    before = read_w2(w2)
    assert before['allocation_records'] == [12.0] and before['line_allocated'] == 12.0

    s1, b1 = manager.post(f"/api/build/{w2['build']}/finish/", {})
    after_reject = read_w2(w2)
    s2, b2 = finish(manager, admin, w2, {'accept_overallocated': 'trim'})
    final = read_w2(w2)
    observe(reject={'status': s1, 'body': b1}, after_reject=after_reject, trim={'status': s2, 'body': b2}, final=final)
    assert s1 == 400 and b1 == {'accept_overallocated': ['Some stock items have been overallocated']}
    assert after_reject == before
    assert s2 == 201 and final['status'] == COMPLETE
    assert final['stock_quantity'] == 90.0, 'trim: excess 2 deallocated, only the required 10 consumed'
    assert final['allocation_records'] == [] and final['stock_allocated'] == 0.0


def test_api_w2_07_overallocation_accepted_consumes_all(manager, admin, w2, read_w2, observe):
    prepare_for_finish(manager, admin, w2, 12)
    status, body = finish(manager, admin, w2, {'accept_overallocated': 'accept'})
    final = read_w2(w2)
    observe(payload={'accept_overallocated': 'accept'}, status=status, body=body, final=final)
    assert status == 201 and final['status'] == COMPLETE
    assert final['stock_quantity'] == 88.0, 'accept: the whole allocation of 12 is consumed'
    assert final['allocation_records'] == []


def test_api_w2_r1_viewer_denied_w2_actions(viewer, manager, admin, w2, read_w2, observe):
    assert allocate(manager, w2, 10)[1] == 201
    assert issue(manager, admin, w2)[0] == 201
    out = create_output(manager, w2)[2]
    before = read_w2(w2)
    b = w2['build']
    asm = fx.find_part(admin, fx.ASSEMBLY['IPN'])['pk']
    attempts = {
        'create-build': viewer.post('/api/build/', {'part': asm, 'quantity': 1, 'reference': 'BO9098', 'title': 'SQE role check (viewer)'}),
        'issue': viewer.post(f'/api/build/{b}/issue/', {}),
        'create-output': viewer.post(f'/api/build/{b}/create-output/', {'quantity': 5}),
        'complete': viewer.post(f'/api/build/{b}/complete/', {'outputs': [{'output': out}], 'location': w2['location']}),
        'finish': viewer.post(f'/api/build/{b}/finish/', {'accept_incomplete': True}),
        'hold': viewer.post(f'/api/build/{b}/hold/', {}),
        'cancel': viewer.post(f'/api/build/{b}/cancel/', {}),
        'delete': viewer.delete(f'/api/build/{b}/'),
    }
    after = read_w2(w2)
    observe(role='sqe_viewer', decisions={k: v[0] for k, v in attempts.items()}, before=before, after=after)
    assert {k: v[0] for k, v in attempts.items()} == {k: 403 for k in attempts}
    assert after == before, 'denied requests change nothing'
    assert fx.get_build(admin, 'BO9098') is None, 'viewer did not create a build'


def test_api_w2_r2_manager_can_hold_and_cancel_but_not_delete(manager, viewer, admin, w2, read_w2, observe):
    b = w2['build']
    s_hold = manager.post(f'/api/build/{b}/hold/', {})[0]
    status_after_hold = build_status(admin, w2)
    s_cancel = manager.post(f'/api/build/{b}/cancel/', {})[0]
    fx.wait_until(lambda: build_status(admin, w2) == CANCELLED, 'status CANCELLED after cancel')
    s_del_mgr = manager.delete(f'/api/build/{b}/')[0]
    s_del_viewer = viewer.delete(f'/api/build/{b}/')[0]
    still_there = admin.get(f'/api/build/{b}/')[0]
    observe(role='sqe_manager', hold=s_hold, status_after_hold=status_after_hold, cancel=s_cancel,
            delete_manager=s_del_mgr, delete_viewer=s_del_viewer, build_exists_after=still_there)
    assert s_hold == 201 and status_after_hold == ON_HOLD
    assert s_cancel == 201
    assert s_del_mgr == 403, 'manager role has no build delete permission'
    assert s_del_viewer == 403
    assert still_there == 200


def test_api_w2_r3_manager_can_create_build(manager, admin, w2, observe):
    """Creating a build is W1/W2 test setup; the manager role has build *add*. The created SQE record
    (BO9098) is removed again by admin: cancelled (waiting for the deferred status), then deleted."""
    asm = fx.find_part(admin, fx.ASSEMBLY['IPN'])['pk']
    status, body = manager.post('/api/build/', {'part': asm, 'quantity': 1, 'reference': 'BO9098', 'title': 'SQE role check (manager)'})
    created = fx.get_build(admin, 'BO9098')
    cleanup = None
    if created:
        assert created['title'].startswith('SQE') and created['part'] == asm
        admin.post(f"/api/build/{created['pk']}/cancel/", {}, expect=201)
        fx.wait_status(admin, created['pk'], CANCELLED)
        cleanup = admin.delete(f"/api/build/{created['pk']}/")[0]
    observe(role='sqe_manager', create_build=status, reference=body.get('reference') if isinstance(body, dict) else None,
            cleanup_delete=cleanup, exists_after_cleanup=fx.get_build(admin, 'BO9098') is not None)
    assert status == 201 and body['reference'] == 'BO9098' and body['status'] == PENDING
    assert cleanup == 204 and fx.get_build(admin, 'BO9098') is None
