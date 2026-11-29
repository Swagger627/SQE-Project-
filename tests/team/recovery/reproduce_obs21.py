"""Second, independent reproduction of OBS-21 for defect triage (Phase 07; standard library only).

    python tests/team/recovery/reproduce_obs21.py      (the Weblate stack must be up; the fixture is reset afterwards)

With the cache/broker container (Valkey) stopped, the translator saves 'Welcome' (PATCH /api/units/{id}/) with a
client timeout of 300 s instead of the recovery test's 60 s, to see whether the request ever ends, and an anonymous
GET of the API root is timed during the outage as a comparison. Afterwards Valkey is started, the unit is read back
and the fixture is reset. Results: out/recovery/obs21_reproduction.json (no tokens or cookies).
"""

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import sqe_fixture as fx  # noqa: E402

COMPOSE = ['docker', 'compose', '-f', os.path.join(ROOT, 'deploy', 'weblate', 'docker-compose.yml')]
OUT = os.path.join(ROOT, 'out', 'recovery', 'obs21_reproduction.json')


def timed(fn):
    t0 = time.time()
    try:
        result = fn()
    except (urllib.error.URLError, OSError) as error:
        result = f'no response: {type(error).__name__}: {str(error)[:100]}'
    return result, round(time.time() - t0, 1)


def main():
    acc = fx.read_env(fx.ACCOUNTS)
    admin, translator = fx.Api(acc['ADMIN_TOKEN']), fx.Api(acc['SQE_TRANSLATOR_TOKEN'])
    uid = fx.units(admin)['Welcome']['id']
    before = admin.get(f'/api/units/{uid}/', expect=200)[1]
    subprocess.run(COMPOSE + ['stop', 'cache'], check=True, capture_output=True, timeout=300)
    try:
        anon = timed(lambda: urllib.request.urlopen(fx.BASE + '/api/', timeout=300).status)
        save = timed(lambda: translator.call('PATCH', f'/api/units/{uid}/', body={'target': ['Bienvenido OBS-21'], 'state': 20}, timeout=300)[0])
    finally:
        subprocess.run(COMPOSE + ['start', 'cache'], check=True, capture_output=True, timeout=300)
    time.sleep(5)
    after = admin.get(f'/api/units/{uid}/', expect=200)[1]
    obs = {'date': time.strftime('%Y-%m-%d %H:%M:%S'), 'client_timeout_s': 300,
           'anonymous_get_api_root_during_outage': {'result': anon[0], 'seconds': anon[1]},
           'translator_patch_during_outage': {'result': save[0], 'seconds': save[1]},
           'unit_before': [before['target'], before['state']], 'unit_after_restart': [after['target'], after['state']]}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(obs, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(obs, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
