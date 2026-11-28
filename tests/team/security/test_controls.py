"""Phase 06 security control review, executed (NFR-03, gate G7). docs/security-testing.md §3.

Each control was first read in the pinned source and configuration (settings_docker.py, accounts/forms.py,
utils/ratelimit.py) and is then checked against the running stack over HTTP:
  SC-01 session and CSRF cookies: HttpOnly and SameSite=Lax (Secure only with HTTPS; this stack is HTTP-only)
  SC-02 a signed-in POST without the CSRF token is refused (403) and changes nothing
  SC-03 a POST with a valid token but a foreign Origin is refused (403) and changes nothing
  SC-04 security headers on the editor page (X-Frame-Options, nosniff, Referrer-Policy, CSP)
  SC-05 an invalid API token is refused (401) without data
  SC-06 login rate limit: 5 failed attempts per address, then a lockout that also refuses correct credentials
Passwords and tokens come from the git-ignored local/sqe-accounts.env and are never printed. Observations (no
credentials, no cookie values) go to out/security/controls.jsonl.
"""

import json
import os
import re
import sys
from urllib.parse import quote

import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'scripts'))
import sqe_fixture as fx  # noqa: E402

BASE = fx.BASE
EDITOR = '/translate/sqe-translation-test/sqe-interface-strings/es/?q=' + quote('source:="Welcome"')
OBS = os.environ.get('SQE_OBS_FILE', 'out/security/controls.jsonl')
TOO_MANY = 'Too many authentication attempts from this location.'
WRONG = 'Please enter the correct username and password.'


class Secrets(dict):
    def __repr__(self):
        return '<SQE accounts, values redacted>'


@pytest.fixture(scope='session')
def accounts():
    return Secrets(fx.read_env(fx.ACCOUNTS))


@pytest.fixture(scope='session')
def admin(accounts):
    return fx.Api(accounts['ADMIN_TOKEN'])


@pytest.fixture
def observe(request):
    def write(data):
        os.makedirs(os.path.dirname(OBS), exist_ok=True)
        with open(OBS, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'test': request.node.name, **data}, ensure_ascii=False) + '\n')
    return write


def login_page(session):
    page = session.get(BASE + '/accounts/login/', timeout=60).text
    return re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page).group(1)


def post_login(session, username, password):
    token = login_page(session)
    return session.post(BASE + '/accounts/login/', timeout=60, allow_redirects=False,
                        headers={'Referer': BASE + '/accounts/login/'},
                        data={'csrfmiddlewaretoken': token, 'username': username, 'password': password, 'next': '/'})


def cookie_flags(response, name):
    """Attributes of one Set-Cookie header (the value itself is dropped)."""
    for header in response.raw.headers.getlist('Set-Cookie'):
        if header.startswith(name + '='):
            parts = [p.strip() for p in header.split(';')[1:]]
            return {p.split('=')[0].lower(): (p.split('=', 1)[1] if '=' in p else True) for p in parts}
    return None


@pytest.fixture(scope='module')
def translator_login(accounts):
    """One real sign-in of the translator (a successful sign-in does not count against the rate limit,
    accounts/forms.py L1076)."""
    s = requests.Session()
    r = post_login(s, 'sqe_translator', accounts['SQE_TRANSLATOR_PASSWORD'])
    assert r.status_code == 302, 'sign-in failed'
    return s, r


def editor_form(session):
    page = session.get(BASE + EDITOR, timeout=60).text
    form = re.search(r'<form action="([^"]+)"\s+method="post"\s+class="translation-form[^"]*"(.*?)</form>', page, re.S)
    assert form, 'editor form not found'
    fields = dict(re.findall(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', form.group(2)))
    fields.pop('fuzzy', None)
    csrf = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page).group(1)
    return form.group(1).replace('&amp;', '&'), fields, csrf


@pytest.fixture
def welcome(admin):
    """'Welcome' translated (state 20) before the test; the fixture is reset after the run (security.ps1)."""
    uid = fx.units(admin)['Welcome']['id']
    admin.call('PATCH', f'/api/units/{uid}/', body={'target': ['Bienvenido'], 'state': 20}, expect=200)

    def read():
        _, u = admin.get(f'/api/units/{uid}/', expect=200)
        return u['target'], u['state']
    return read


def test_sc01_cookie_flags(translator_login, observe):
    _, r = translator_login
    session = cookie_flags(r, 'sessionid')                      # set by the successful sign-in
    page = requests.get(BASE + '/accounts/login/', timeout=60)  # the sign-in form as an anonymous visitor
    anonymous_session = cookie_flags(page, 'sessionid')
    csrf = cookie_flags(page, 'csrftoken')
    observe({'sessionid_after_sign_in': session, 'sessionid_on_sign_in_form': anonymous_session, 'csrftoken': csrf})
    for flags in (session, anonymous_session):
        assert flags and flags.get('httponly') is True and flags.get('samesite') == 'Lax'
        # plain-HTTP local deployment (WEBLATE_ENABLE_HTTPS not set): Secure is off by design (settings_docker L1204)
        assert 'secure' not in flags
    # CSRF_USE_SESSIONS = True (settings_docker L1201): the CSRF token is kept in the server-side session, so no
    # csrftoken cookie exists that a script could read
    assert csrf is None


def test_sc02_post_without_csrf_token_refused(translator_login, welcome, observe):
    s, _ = translator_login
    action, fields, _ = editor_form(s)
    assert fields.pop('csrfmiddlewaretoken', None), 'the editor form carries the token as a hidden field'
    r = s.post(BASE + action, data=dict(fields, target_0='Sin token', **{'save-stay': ''}), timeout=60,
               headers={'Referer': BASE + EDITOR}, allow_redirects=False)
    observe({'status': r.status_code, 'read_back': welcome()})
    assert r.status_code == 403
    assert welcome() == (['Bienvenido'], 20)


def test_sc03_post_with_foreign_origin_refused(translator_login, welcome, observe):
    s, _ = translator_login
    action, fields, csrf = editor_form(s)
    fields.pop('csrfmiddlewaretoken', None)
    r = s.post(BASE + action, data=dict(fields, target_0='Otro origen', csrfmiddlewaretoken=csrf, **{'save-stay': ''}),
               timeout=60, allow_redirects=False,
               headers={'Origin': 'http://attacker.example', 'Referer': 'http://attacker.example/form.html'})
    observe({'status': r.status_code, 'read_back': welcome()})
    assert r.status_code == 403
    assert welcome() == (['Bienvenido'], 20)
    # control: the same request from the site's own origin is accepted
    action, fields, csrf = editor_form(s)
    fields.pop('csrfmiddlewaretoken', None)
    ok = s.post(BASE + action, data=dict(fields, target_0='Mismo origen', csrfmiddlewaretoken=csrf, **{'save-stay': ''}),
                timeout=60, headers={'Referer': BASE + EDITOR})
    observe({'control_status': ok.status_code, 'control_read_back': welcome()})
    assert ok.status_code == 200 and welcome() == (['Mismo origen'], 20)


def test_sc04_security_headers(translator_login, observe):
    s, _ = translator_login
    r = s.get(BASE + EDITOR, timeout=60)
    h = {k: r.headers.get(k) for k in ('X-Frame-Options', 'X-Content-Type-Options', 'Referrer-Policy',
                                        'Content-Security-Policy', 'Cross-Origin-Opener-Policy',
                                        'Strict-Transport-Security')}
    observe({'status': r.status_code, 'headers': h})
    assert r.status_code == 200
    assert h['X-Frame-Options'] == 'DENY'
    assert h['X-Content-Type-Options'] == 'nosniff'
    assert h['Referrer-Policy'] == 'same-origin'
    assert h['Content-Security-Policy']
    assert h['Strict-Transport-Security'] is None   # HSTS only with HTTPS (settings_docker L1274)


def test_sc05_invalid_api_token(observe):
    r = requests.get(BASE + fx.translation_path() + 'units/', timeout=60,
                     headers={'Authorization': 'Token invalid-token-for-sqe-test', 'Accept': 'application/json'})
    observe({'status': r.status_code, 'body': r.text[:120]})
    assert r.status_code == 401
    assert 'results' not in r.text


def test_sc07_api_rate_limit_headers(accounts, observe):
    """API throttling is active for the tested roles: translator 5000/hour, anonymous 100/day (settings_docker
    L1434-1435; only the admin setup account has an override, environment.md §8). Read from the headers of one
    request each, without using up the limit."""
    seen = {}
    for role, headers in (('translator', {'Authorization': f"Token {accounts['SQE_TRANSLATOR_TOKEN']}"}), ('anonymous', {})):
        r = requests.get(BASE + '/api/', timeout=60, headers=dict(headers, Accept='application/json'))
        seen[role] = {'status': r.status_code, 'limit': r.headers.get('X-RateLimit-Limit'),
                      'remaining': r.headers.get('X-RateLimit-Remaining'), 'reset': r.headers.get('X-RateLimit-Reset')}
    observe(seen)
    assert seen['translator']['limit'] == '5000'
    assert seen['anonymous']['limit'] == '100'


def test_sc06_login_rate_limit(accounts, observe):
    """Runs last in this file. Uses a username that does not exist, so no real account collects failed sign-ins
    (AUTH_LOCK_ATTEMPTS); the lockout is per address and security.ps1 clears it after the run."""
    seen = []
    s = requests.Session()
    for attempt in range(1, 7):
        r = post_login(s, 'sqe_no_such_user', f'wrong-password-{attempt}')
        seen.append('lockout' if TOO_MANY in r.text else 'wrong credentials' if WRONG in r.text else f'HTTP {r.status_code}')
    # during the lockout even the correct password of a real account is refused
    r = post_login(requests.Session(), 'sqe_translator', accounts['SQE_TRANSLATOR_PASSWORD'])
    correct = 'lockout' if TOO_MANY in r.text else f'HTTP {r.status_code}'
    observe({'attempts_1_to_6': seen, 'correct_password_during_lockout': correct})
    assert seen == ['wrong credentials'] * 5 + ['lockout']
    assert correct == 'lockout'
