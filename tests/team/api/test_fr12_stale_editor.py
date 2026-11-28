"""FR-12: a save from an editor that shows an outdated review state is refused (BR-03, BR-04).

The REST API has no 'expected state' field, so this rule (F08 TranslationForm.clean L894-899 -> F11
Unit.validate_review_state) is tested at HTTP level through the editor form, as a signed-in translator:
  API-FR12-01 control: the editor form saves normally when nothing changed meanwhile.
  API-FR12-02 the reviewer sends the unit back (20 -> 10) while the editor is open; the translator's save is
              refused with the stale-state message, and the reviewer's state is kept.
The translator's password is read from the git-ignored local/sqe-accounts.env and never printed.
"""

import re
from urllib.parse import quote

import pytest
import requests

from conftest import BASE

EDITOR = '/translate/sqe-translation-test/sqe-interface-strings/es/?q=' + quote('source:="Welcome"')
# With review on, Weblate labels state 20 'Waiting for review' (get_state_label); the message uses that label.
STALE = 'The review state of this string has changed from Waiting for review to Needs editing while you were editing it.'


def signed_in(accounts, username):
    s = requests.Session()
    page = s.get(BASE + '/accounts/login/', timeout=60).text
    csrf = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page).group(1)
    r = s.post(BASE + '/accounts/login/', timeout=60, headers={'Referer': BASE + '/accounts/login/'},
               data={'csrfmiddlewaretoken': csrf, 'username': username, 'password': accounts[f'{username.upper()}_PASSWORD'], 'next': '/'})
    assert r.status_code == 200 and '/accounts/login/' not in r.url, 'sign-in failed'
    return s


def open_editor(session):
    page = session.get(BASE + EDITOR, timeout=60).text
    form = re.search(r'<form action="([^"]+)"\s+method="post"\s+class="translation-form[^"]*"(.*?)</form>', page, re.S)
    assert form, 'editor form not found'
    fields = {name: value for name, value in re.findall(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', form.group(2))}
    fields.pop('fuzzy', None)   # unticked checkbox: not submitted
    return form.group(1).replace('&amp;', '&'), fields


def submit(session, action, fields, text):
    data = dict(fields, target_0=text)
    data['save-stay'] = ''
    return session.post(BASE + action, data=data, timeout=60, headers={'Referer': BASE + EDITOR})


@pytest.fixture
def translated(roles, fixture):
    status, _ = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 20})
    assert status == 200
    return fixture


def test_api_fr12_01_editor_save_control(accounts, translated, observe):
    s = signed_in(accounts, 'sqe_translator')
    action, fields = open_editor(s)
    r = submit(s, action, fields, 'Bienvenido corregido')
    after = translated.text_state('Welcome')
    observe({'initial_state': fields.get('initial_state'), 'status': r.status_code, 'read_back': after})
    assert fields.get('initial_state') == '20'
    assert r.status_code == 200 and STALE not in r.text
    assert after == (['Bienvenido corregido'], 20), 'the form path saves when nothing changed meanwhile'


def test_api_fr12_02_stale_editor_refused(accounts, roles, translated, observe):
    s = signed_in(accounts, 'sqe_translator')
    action, fields = open_editor(s)                     # editor shows state 20
    status, _ = roles['reviewer'].patch_unit(translated.ids['Welcome'], {'target': ['Bienvenido'], 'state': 10})
    assert status == 200                                 # reviewer sends it back meanwhile
    before = translated.snapshot()
    r = submit(s, action, fields, 'Bienvenido corregido')
    observe({'reviewer_status': status, 'post_status': r.status_code, 'stale_message_shown': STALE in r.text,
             'read_back': translated.text_state('Welcome')})
    assert STALE in r.text, 'the editor explains the conflict'
    assert translated.snapshot() == before and translated.text_state('Welcome') == (['Bienvenido'], 10), \
        "the reviewer's decision is kept; the stale save changed nothing"
