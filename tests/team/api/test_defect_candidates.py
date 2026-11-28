"""Defect candidates found by the API tests. Each test asserts the DOCUMENTED behaviour and is a strict xfail linked
to a reproducible candidate, so a future fix turns it into an unexpected pass that pytest reports (xfail_strict).

API-DC01  PUT /api/units/{id}/ on a translation unit (docs/api.rst L3143-3153: "Performs full update on translation
          unit"; labels "available on source units"). Observed: without `labels` -> 400 "This field is required";
          with `labels` -> 403 "Source strings properties can be set only on source strings" (S/api/views.py
          L4852-4857). So a full update of a translation unit can never succeed, for any role including admin
          (evidence/phase03/09_probe_put.txt). PATCH works, so W1/W2 are not blocked.
"""

import pytest

from conftest import error_detail


BODIES = [{'target': ['Bienvenido'], 'state': 20}, {'target': ['Bienvenido'], 'state': 20, 'labels': []}]
IDS = ['without-labels', 'with-empty-labels']
OBSERVED = {'without-labels': (400, 'labels: This field is required.'),
            'with-empty-labels': (403, 'Source strings properties can be set only on source strings')}


@pytest.mark.parametrize('body', BODIES, ids=IDS)
def test_api_dc01_put_refusal_changes_nothing(roles, fixture, observe, body, request):
    """Current behaviour (not xfail): the refused PUT reports its reason and leaves every unit unchanged."""
    case = request.node.callspec.id
    before = fixture.snapshot()
    status, resp = roles['translator'].call('PUT', f"/api/units/{fixture.ids['Welcome']}/", body)
    observe({'body': body, 'status': status, 'error': error_detail(resp)})
    assert (status, OBSERVED[case][1] in error_detail(resp)) == (OBSERVED[case][0], True), resp
    assert fixture.snapshot() == before


@pytest.mark.xfail(strict=True, reason='DC-01: PUT full update cannot succeed on a translation unit (labels required by the serializer, refused by the view)')
@pytest.mark.parametrize('body', BODIES, ids=IDS)
def test_api_dc01_put_full_update_of_translation_unit(roles, fixture, observe, body):
    """Documented behaviour (docs/api.rst L3143-3153): a full update of a translation unit succeeds."""
    status, resp = roles['translator'].call('PUT', f"/api/units/{fixture.ids['Welcome']}/", body)
    observe({'body': body, 'status': status})
    assert status == 200, f'documented full update refused: {error_detail(resp)}'
    assert fixture.text_state('Welcome') == (['Bienvenido'], 20)
