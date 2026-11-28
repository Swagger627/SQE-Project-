"""Shared fixtures for the Weblate W1/W2 API tests (pytest + requests).

Every test starts from the SQE fixture baseline: `restore` runs `sqe_fixture.restore_api` (REST API only) before
the test, so tests are independent and never touch records outside project `sqe-translation-test`.
Tokens come from the git-ignored local/sqe-accounts.env and are never printed. Observations (requests, status
codes, read-back text and state; no credentials) are appended to out/api/observations.jsonl as evidence.
"""

import json
import os
import sys
import time

import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'scripts'))
import sqe_fixture as fx  # noqa: E402

BASE = fx.BASE
OBS_FILE = os.environ.get('SQE_OBS_FILE', 'out/api/observations.jsonl')
TRANSLATION = fx.translation_path()
THROTTLED = []   # requests answered 429 and retried (reported at the end of the session)


class Client:
    """A REST client acting as one Weblate user (token auth), or anonymous when token is None."""

    def __init__(self, name, token):
        self.name = name
        self.session = requests.Session()
        self.session.headers['Accept'] = 'application/json'
        if token:
            self.session.headers['Authorization'] = f'Token {token}'

    def call(self, method, path, body=None, params=None):
        for attempt in range(5):   # bounded: Weblate's throttle refuses before processing, so a retry is safe
            r = self.session.request(method, BASE + path, json=body, params=params, timeout=120)
            if r.status_code != 429:
                break
            THROTTLED.append(f'{self.name} {method} {path}')
            time.sleep(min(int(r.headers.get('Retry-After', '2')), 30))
        try:
            payload = r.json()
        except ValueError:
            payload = r.text[:300]
        return r.status_code, payload

    def patch_unit(self, unit_id, body):
        return self.call('PATCH', f'/api/units/{unit_id}/', body)


class Accounts(dict):
    """Credentials of the synthetic test accounts. The repr is redacted, because pytest prints the arguments of a
    failing test in its traceback; a plain dict leaked the values into a saved run log once (Phase 03, run 1)."""

    def __repr__(self):
        return f'<SQE accounts: {len(self)} entries, values redacted>'


@pytest.fixture(scope='session')
def accounts():
    acc = Accounts(fx.read_env(fx.ACCOUNTS))
    missing = [k for k in ('ADMIN_TOKEN', 'SQE_TRANSLATOR_TOKEN', 'SQE_REVIEWER_TOKEN', 'SQE_OUTSIDER_TOKEN') if k not in acc]
    assert not missing, f'run ./scripts/weblate.ps1 seed first (missing {missing})'
    return acc


@pytest.fixture(scope='session')
def admin_api(accounts):
    return fx.Api(accounts['ADMIN_TOKEN'])


@pytest.fixture(scope='session')
def roles(accounts):
    return {'translator': Client('translator', accounts['SQE_TRANSLATOR_TOKEN']),
            'reviewer': Client('reviewer', accounts['SQE_REVIEWER_TOKEN']),
            'outsider': Client('outsider', accounts['SQE_OUTSIDER_TOKEN']),
            'anonymous': Client('anonymous', None),
            'admin': Client('admin', accounts['ADMIN_TOKEN'])}


class Fixture:
    """Read-back and setup helpers for the 5 SQE units. Reads are done as admin (independent of the acting role),
    with as few requests as possible: one list request returns all 5 units with text and state."""

    def __init__(self, admin_api):
        self.a = admin_api
        self.ids = {src: u['id'] for src, u in fx.units(admin_api).items()}
        self.dirty = set()

    def unit(self, src):
        _, u = self.a.get(f'/api/units/{self.ids[src]}/', expect=200)
        return u

    def text_state(self, src):
        u = self.unit(src)
        return u['target'], u['state']

    def snapshot(self):
        """Text and state of every SQE unit plus the unit count: compared before/after a refused request."""
        units = fx.units(self.a)
        return {src: (u['target'], u['state']) for src, u in units.items()}, len(units)

    def fails_max_length(self, src):
        """True if the unit fails the max-length quality check (Weblate search `check:max-length`). Used instead of
        `has_failing_check`, which also counts unrelated checks such as 'Has been translated' (OBS-07)."""
        found = self.a.items(f'{TRANSLATION}units/?q=check%3Amax-length')
        return self.ids[src] in {u['id'] for u in found}

    def change_count(self):
        """Number of change entries of the SQE translation (the API's total count; one request)."""
        return self.a.get(f'{TRANSLATION}changes/?page_size=1', expect=200)[1]['count']

    def set_state(self, src, target, state):
        """Bring a unit to a start state as admin (setup only; admin may approve)."""
        self.a.call('PATCH', f'/api/units/{self.ids[src]}/', body={'target': [target], 'state': state}, expect=200)

    def set_review(self, on):
        self.dirty.add('review')
        self.a.call('PATCH', fx.project_path(), body={'translation_review': on}, expect=200)

    def set_enforced(self, checks):
        self.dirty.add('enforced')
        self.a.call('PATCH', fx.component_path(), body={'enforced_checks': checks}, expect=200)

    def restore(self):
        """Light per-test restore: settings a test changed, then every unit not at (empty, 0). The full restore
        (teams, settings, pending file writes) runs once per session (fixture `session_baseline`)."""
        if 'review' in self.dirty:
            self.a.call('PATCH', fx.project_path(), body={'translation_review': True}, expect=200)
        if 'enforced' in self.dirty:
            self.a.call('PATCH', fx.component_path(), body={'enforced_checks': fx.ENFORCED_CHECKS}, expect=200)
        self.dirty.clear()
        for src, u in fx.units(self.a).items():
            if u['state'] != 0 or any(u['target']):
                self.a.call('PATCH', f"/api/units/{u['id']}/", body={'target': [''], 'state': 0}, expect=200)


@pytest.fixture(scope='session')
def session_baseline(admin_api):
    """Full restore and baseline check before and after the whole session (also writes pending changes to the PO file)."""
    fx.restore_api(admin_api, [])
    problems = fx.at_baseline(fx.state(admin_api))
    assert not problems, f'fixture not at baseline before the tests: {problems}'
    yield
    fx.restore_api(admin_api, [])
    print('throttled requests retried:', len(THROTTLED), 'baseline after session:', fx.at_baseline(fx.state(admin_api)) or 'OK')


@pytest.fixture
def fixture(admin_api, session_baseline):
    f = Fixture(admin_api)
    f.restore()
    yield f
    f.restore()   # leave the shared stack at baseline after every test


@pytest.fixture
def observe(request):
    entries = []
    yield entries.append
    os.makedirs(os.path.dirname(OBS_FILE), exist_ok=True)
    with open(OBS_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'test': request.node.nodeid, 'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                            'observations': entries}, ensure_ascii=False) + '\n')


def short(value, limit=40):
    """Readable form of long texts in observations."""
    if isinstance(value, list):
        return [short(v, limit) for v in value]
    if isinstance(value, str) and len(value) > limit:
        return f'<{len(value)} chars>'
    return value


def error_detail(body):
    """All error messages of a Weblate error response as one string (for message assertions)."""
    if isinstance(body, dict) and 'errors' in body:
        return ' | '.join(f"{e.get('attr')}: {e.get('detail')}" for e in body['errors'])
    return str(body)
