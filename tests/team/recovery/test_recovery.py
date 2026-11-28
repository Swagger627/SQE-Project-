"""NF-REC-01/02: recovery after a dependency failure during a save (NFR-04, risk PR-11, gate G9).

NFR-04: after a dependency failure during a save, the unit holds either the old or the new value and no duplicate
change; a retry succeeds. For each dependency of the save path (PostgreSQL `database`, Valkey `cache`, which is also
the Celery broker):
  1. 'Welcome' is translated ('Bienvenido', state 20); the translation's change count is read.
  2. The dependency is stopped (`docker compose stop`) and the translator saves 'Bienvenido corregido'
     (PATCH /api/units/{id}/). The response (or the missing response) is recorded.
  3. The dependency is started again; the time until Weblate answers again is measured.
  4. Read-back: text and state are the old or the new value, never anything else; the change count grew by 1 only if
     the new value is stored.
  5. The translator retries the same save: HTTP 200, the new value is stored, the change count is exactly +1 over
     step 1 (no duplicate). A second retry changes nothing (FR-05).
  6. The pending change is written to the PO file (repository commit as admin): the file holds the new value once.
Runs on the host (it controls the containers): ./scripts/performance.ps1 recovery. Tokens come from the git-ignored
local/sqe-accounts.env and are never printed. Observations go to out/recovery/observations.jsonl.
"""

import json
import os
import subprocess
import sys
import time
import urllib.error

import pytest

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import sqe_fixture as fx  # noqa: E402

COMPOSE = ['docker', 'compose', '-f', os.path.join(ROOT, 'deploy', 'weblate', 'docker-compose.yml')]
OBS = os.path.join(ROOT, 'out', 'recovery', 'observations.jsonl')
OLD, NEW = ['Bienvenido'], ['Bienvenido corregido']


def compose(*args):
    subprocess.run(COMPOSE + list(args), check=True, capture_output=True, text=True, timeout=300)


def save(api, uid, timeout=60):
    """PATCH as the given user; returns (status or the error seen, short body)."""
    try:
        status, payload = api.call('PATCH', f'/api/units/{uid}/', body={'target': NEW, 'state': 20}, timeout=timeout)
        return status, str(payload)[:160]
    except (urllib.error.URLError, OSError) as error:   # no HTTP answer at all (connection reset, timeout)
        return 'no response', type(error).__name__ + ': ' + str(error)[:120]


def wait_answers(admin, uid, timeout=300):
    """Seconds until a read of the unit through the API answers 200 again."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            if admin.call('GET', f'/api/units/{uid}/', timeout=10)[0] == 200:
                return round(time.time() - t0, 1)
        except (urllib.error.URLError, OSError):
            pass
        time.sleep(1)
    raise AssertionError(f'Weblate did not answer within {timeout} s')


@pytest.fixture(scope='module')
def apis():
    acc = fx.read_env(fx.ACCOUNTS)
    return fx.Api(acc['ADMIN_TOKEN']), fx.Api(acc['SQE_TRANSLATOR_TOKEN'])


@pytest.mark.parametrize('service', ['database', 'cache'])
def test_rec_dependency_failure_during_save(service, apis):
    admin, translator = apis
    uid = fx.units(admin)['Welcome']['id']
    changes_path = f'{fx.translation_path()}changes/?page_size=1'

    def read():
        _, u = admin.get(f'/api/units/{uid}/', expect=200)
        return u['target'], u['state']

    def changes():
        return admin.get(changes_path, expect=200)[1]['count']

    admin.call('PATCH', f'/api/units/{uid}/', body={'target': OLD, 'state': 20}, expect=200)
    before, c0 = read(), changes()
    assert before == (OLD, 20)

    compose('stop', service)
    try:
        during = save(translator, uid)
    finally:
        compose('start', service)
    recovery_s = wait_answers(admin, uid)

    after_failure, c1 = read(), changes()
    retry = save(translator, uid)
    after_retry, c2 = read(), changes()
    second = save(translator, uid)
    c3 = changes()
    admin.call('POST', fx.component_path() + 'repository/', body={'operation': 'commit'}, expect=200, timeout=1200)
    in_file = fx.file_translations(admin).get('Welcome')

    obs = {'service': service, 'save_during_outage': during, 'seconds_until_answering_again': recovery_s,
           'read_back_after_failure': after_failure, 'changes_added_by_failed_save': c1 - c0,
           'retry': retry[0], 'read_back_after_retry': after_retry, 'changes_after_retry': c2 - c0,
           'second_retry': second[0], 'changes_after_second_retry': c3 - c0, 'po_file_value': in_file}
    os.makedirs(os.path.dirname(OBS), exist_ok=True)
    with open(OBS, 'a', encoding='utf-8') as f:
        f.write(json.dumps(obs, ensure_ascii=False) + '\n')
    print(json.dumps(obs, ensure_ascii=False, indent=1))

    # the failed save left the old or the new value, nothing in between, and at most its own one change entry
    assert after_failure in ((OLD, 20), (NEW, 20))
    assert c1 - c0 == (1 if after_failure == (NEW, 20) else 0)
    # the retry succeeds and the history holds exactly one change for the edit (no duplicate)
    assert retry[0] == 200 and after_retry == (NEW, 20) and c2 - c0 == 1
    assert second[0] == 200 and c3 == c2
    # database and PO file agree
    assert in_file == NEW[0]
