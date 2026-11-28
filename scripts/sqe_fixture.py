"""SQE Weblate fixture: seed, verify and reset the synthetic translation project (standard library only).

    python scripts/sqe_fixture.py seed     create or repair users, project, component, teams (idempotent)
    python scripts/sqe_fixture.py verify   check the fixture is at its baseline (exit 1 if not)
    python scripts/sqe_fixture.py reset    restore the SQE fixture to its baseline, then verify

Everything the fixture owns is named "sqe" (users sqe_translator / sqe_reviewer, project slug
sqe-translation-test). Nothing else in Weblate is read for changes or touched.

Mechanisms (all supported by Weblate, no SQL):
  * users, passwords and API tokens: Django ORM through `weblate shell` in the container (the REST API
    cannot set passwords); secrets go only to the git-ignored local/sqe-accounts.env;
  * project, component, translation, team membership, unit reset: the REST API as the admin user.
"""

import io
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BASE = os.environ.get('SQE_WEBLATE_URL', 'http://127.0.0.1:8080')
CONTAINER = 'sqe-weblate-weblate-1'
ACCOUNTS = os.path.join(ROOT, 'local', 'sqe-accounts.env')

PROJECT = {'name': 'SQE Translation Test', 'slug': 'sqe-translation-test', 'web': 'https://example.com/',
           'translation_review': True, 'source_review': False, 'access_control': 100}   # 100 = Private
COMPONENT = {'name': 'SQE Interface Strings', 'slug': 'sqe-interface-strings', 'file_format': 'po',
             'filemask': 'po/*.po', 'new_base': 'po/sqe.pot', 'source_language': 'en', 'vcs': 'local',
             'repo': 'local:'}
ENFORCED_CHECKS = ['max-length']
LANGUAGE = 'es'
MAX_LENGTH = 20      # "#, max-length:20" on every string
# msgid -> purpose (see docs/workflows.md)
STRINGS = {
    'Welcome': 'W1/W2 main path: translate, then approve',
    'Save changes': 'BR-01 length boundaries',
    'Cancel': 'W2 alternative: send back for editing',
    'Account settings': 'BR-03 protection of approved strings',
    'Invalid input': 'BR-04 text/state combinations',
}
# username -> (full name, project team); sqe_outsider is a signed-in user in NO project team (FR-06, assumption A-04)
USERS = {'sqe_translator': ('SQE Translator', 'Translate'), 'sqe_reviewer': ('SQE Reviewer', 'Review'),
         'sqe_outsider': ('SQE Outsider', None)}


# ------------------------------------------------------------------ helpers
def read_env(path):
    out = {}
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            if '=' in line and not line.lstrip().startswith('#'):
                k, v = line.rstrip('\n').split('=', 1)
                out[k] = v
    return out


def write_accounts(values):
    os.makedirs(os.path.dirname(ACCOUNTS), exist_ok=True)
    with open(ACCOUNTS, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# SQE test accounts (git-ignored; never commit or print)\n')
        for k in sorted(values):
            f.write(f'{k}={values[k]}\n')


def shell(code, data):
    """Run Django ORM code inside the Weblate container; inputs and outputs travel as JSON on stdin/stdout."""
    program = 'import json, sys\nDATA = json.loads(' + repr(json.dumps(data)) + ')\n' + code
    r = subprocess.run(['docker', 'exec', '-i', CONTAINER, 'weblate', 'shell'], input=program,
                       capture_output=True, text=True, timeout=300)
    marker = [line for line in r.stdout.splitlines() if line.startswith('SQE_RESULT ')]
    if r.returncode != 0 or not marker:
        raise RuntimeError(f'weblate shell failed (exit {r.returncode}): {r.stderr[-800:]}')
    return json.loads(marker[-1][len('SQE_RESULT '):])


class Api:
    def __init__(self, token):
        self.token = token

    def call(self, method, path, body=None, files=None, expect=None, timeout=120):
        url = path if path.startswith('http') else BASE + path
        headers = {'Authorization': f'Token {self.token}', 'Accept': 'application/json'}
        data = None
        if files is not None:
            boundary = uuid.uuid4().hex
            parts = []
            for k, v in (body or {}).items():
                parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
            for k, (name, content) in files.items():
                parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\n'
                             'Content-Type: application/octet-stream\r\n\r\n'.encode() + content + b'\r\n')
            data = b''.join(parts) + f'--{boundary}--\r\n'.encode()
            headers['Content-Type'] = f'multipart/form-data; boundary={boundary}'
        elif body is not None:
            data = json.dumps(body).encode()
            headers['Content-Type'] = 'application/json'
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
        try:
            payload = json.loads(raw) if raw else None
        except ValueError:
            payload = raw.decode(errors='replace')[:500]
        if expect is not None and status != expect:
            raise RuntimeError(f'{method} {path} -> {status} (expected {expect}): {str(payload)[:500]}')
        return status, payload

    def get(self, path, **kw):
        return self.call('GET', path, **kw)

    def items(self, path):
        out, url = [], path
        while url:
            _, page = self.get(url, expect=200)
            out += page['results']
            url = page.get('next')
            if url:   # Weblate builds 'next' from its site domain; keep requests on the configured base URL
                parts = urllib.parse.urlsplit(url)
                url = parts.path + ('?' + parts.query if parts.query else '')
        return out


def wait_api(timeout=600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(BASE + '/api/', timeout=10) as r:
                if r.status == 200:
                    return
        except urllib.error.HTTPError as error:
            # Weblate answered: it is up. 429 is its anonymous rate limit (100 requests per day, OBS-11), which
            # anonymous checks and the anonymous browser tests can use up; 401/403 are also answers.
            if error.code in (401, 403, 429):
                return
        except OSError:
            pass
        time.sleep(3)
    raise RuntimeError(f'Weblate API not reachable at {BASE}')


# ------------------------------------------------------------------ users and tokens (ORM)
USERS_CODE = r'''
from rest_framework.authtoken.models import Token
from weblate.auth.models import User
out = {}
for username, info in DATA['users'].items():
    user = User.objects.filter(username=username).first()
    created = user is None
    if created:
        user = User.objects.create(username=username, email=info['email'], full_name=info['full_name'])
    changed = []
    for field in ('email', 'full_name'):
        if getattr(user, field) != info[field]:
            setattr(user, field, info[field]); changed.append(field)
    if not user.is_active:
        user.is_active = True; changed.append('is_active')
    if user.is_superuser:
        raise SystemExit(f'{username} unexpectedly has superuser rights')
    if not user.check_password(info['password']):
        user.set_password(info['password']); changed.append('password')
    user.save()
    out[username] = {'created': created, 'changed': changed, 'token': Token.objects.get_or_create(user=user)[0].key}
admin = User.objects.get(username='admin')
out['admin'] = {'token': Token.objects.get_or_create(user=admin)[0].key}
print('SQE_RESULT ' + json.dumps(out))
'''


def ensure_users(log):
    acc = read_env(ACCOUNTS)
    for u in USERS:
        acc.setdefault(f'{u.upper()}_PASSWORD', secrets.token_urlsafe(18))
    users = {u: {'email': f'{u.replace("_", "-")}@example.com', 'full_name': USERS[u][0],
                 'password': acc[f'{u.upper()}_PASSWORD']} for u in USERS}
    result = shell(USERS_CODE, {'users': users})
    for u in USERS:
        acc[f'{u.upper()}_TOKEN'] = result[u]['token']
        if result[u]['created'] or result[u]['changed']:
            log.append(f"user {u}: {'created' if result[u]['created'] else 'repaired ' + ','.join(result[u]['changed'])}")
    acc['ADMIN_TOKEN'] = result['admin']['token']
    write_accounts(acc)
    return acc


# ------------------------------------------------------------------ project, component, teams (API)
def po_files():
    head = ('msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n"Content-Transfer-Encoding: 8bit\\n"\n')
    def body(lang):
        h = head + (f'"Language: {lang}\\n"\n' if lang else '')
        return h + ''.join(f'\n#, max-length:{MAX_LENGTH}\nmsgid "{s}"\nmsgstr ""\n' for s in STRINGS)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('po/sqe.pot', body(None))
        z.writestr(f'po/{LANGUAGE}.po', body(LANGUAGE))
    return buf.getvalue()


def project_path():
    return f"/api/projects/{PROJECT['slug']}/"


def component_path():
    return f"/api/components/{PROJECT['slug']}/{COMPONENT['slug']}/"


def translation_path():
    return f"/api/translations/{PROJECT['slug']}/{COMPONENT['slug']}/{LANGUAGE}/"


def ensure_project(a, log):
    status, p = a.get(project_path())
    if status == 404:
        a.call('POST', '/api/projects/', body=PROJECT, expect=201)
        log.append(f"project {PROJECT['slug']}: created")
        p = a.get(project_path(), expect=200)[1]
    fix = {k: v for k, v in PROJECT.items() if k in ('translation_review', 'source_review', 'access_control') and p.get(k) != v}
    if fix:
        a.call('PATCH', project_path(), body=fix, expect=200)
        log.append(f"project {PROJECT['slug']}: repaired {sorted(fix)}")


def ensure_component(a, log):
    status, c = a.get(component_path())
    if status == 404:
        a.call('POST', f"/api/projects/{PROJECT['slug']}/components/", body=COMPONENT,
               files={'zipfile': ('sqe.zip', po_files())}, expect=201)
        log.append(f"component {COMPONENT['slug']}: created from po/sqe.pot and po/{LANGUAGE}.po")
        c = a.get(component_path(), expect=200)[1]
    if sorted(c.get('enforced_checks') or []) != ENFORCED_CHECKS:
        a.call('PATCH', component_path(), body={'enforced_checks': ENFORCED_CHECKS}, expect=200)
        log.append(f'component: enforced_checks set to {ENFORCED_CHECKS}')
    if a.get(translation_path())[0] == 404:
        a.call('POST', f"{component_path()}translations/", body={'language_code': LANGUAGE}, expect=201)
        log.append(f'translation {LANGUAGE}: added')


def project_teams(a):
    _, p = a.get(project_path(), expect=200)
    teams = {}
    for g in a.items('/api/groups/'):
        if g.get('defining_project') == p['url']:
            teams[g['name']] = g
    return teams


def ensure_teams(a, log):
    teams = project_teams(a)
    for username, (_, team) in USERS.items():
        if team is not None and team not in teams:
            raise RuntimeError(f'project team "{team}" not found (expected for a private project)')
        _, u = a.get(f'/api/users/{username}/', expect=200)
        groups = set(u.get('groups', []))
        wanted = teams[team]['url'] if team else None
        others = {t['url'] for name, t in teams.items() if name != team} & groups
        if wanted and wanted not in groups:
            a.call('POST', f'/api/users/{username}/groups/', body={'group_id': teams[team]['id']}, expect=200)
            log.append(f'user {username}: added to project team {team}')
        for url in others:
            gid = int(url.rstrip('/').rsplit('/', 1)[1])
            a.call('DELETE', f'/api/users/{username}/groups/', body={'group_id': gid}, expect=200)
            log.append(f'user {username}: removed from other project team {url}')


# ------------------------------------------------------------------ units
def units(a):
    return {u['source'][0]: u for u in a.items(f'{translation_path()}units/')}


def reset_units(a, log):
    for source, u in units(a).items():
        if source not in STRINGS:
            raise RuntimeError(f'unexpected unit {source!r} in the SQE translation')
        if u['state'] != 0 or any(u['target']):
            a.call('PATCH', f"/api/units/{u['id']}/", body={'state': 0, 'target': ['']}, expect=200)
            log.append(f'unit {source!r}: state {u["state"]} -> 0 (untranslated)')
        for s in a.items(f"/api/units/{u['id']}/suggestions/") if u.get('has_suggestion') else []:
            a.call('DELETE', f"/api/suggestions/{s['id']}/", expect=204)
            log.append(f'unit {source!r}: suggestion {s["id"]} removed')
    # Weblate keeps edits as pending changes and writes them to the PO file later; commit them now so the
    # file in the component's repository matches the database (supported repository operation).
    if a.get(component_path() + 'repository/', expect=200)[1].get('needs_commit'):
        # Weblate writes one commit per pending change (about 1.3 s each on the test laptop); after a full API
        # suite run there are a few hundred, so the commit request needs far longer than the default 120 s
        a.call('POST', component_path() + 'repository/', body={'operation': 'commit'}, expect=200, timeout=1200)
        log.append('component: pending changes committed to the PO file')


def restore_api(a, log, units_too=True):
    """Everything reset needs except users and passwords: project and component settings, team membership,
    unit text and state, pending file writes. REST API only, so API tests can call it without Docker access."""
    ensure_project(a, log)
    ensure_component(a, log)
    ensure_teams(a, log)
    if units_too:
        reset_units(a, log)


def file_translations(a):
    """msgstr values of the downloaded es.po (the file Weblate stores), header excluded."""
    import re
    req = urllib.request.Request(BASE + translation_path() + 'file/', headers={'Authorization': f'Token {a.token}'})
    text = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
    pairs = re.findall(r'^msgid "(.*)"\nmsgstr "(.*)"', text, re.M)
    return {mid: mstr for mid, mstr in pairs if mid}


# ------------------------------------------------------------------ state and verify
def state(a):
    _, p = a.get(project_path())
    _, c = a.get(component_path())
    teams = project_teams(a)
    members = {}
    for username, (_, team) in USERS.items():
        _, u = a.get(f'/api/users/{username}/')
        members[username] = sorted(name for name, t in teams.items() if t['url'] in (u.get('groups') or []))
    return {
        'project': {k: p.get(k) for k in ('slug', 'translation_review', 'source_review', 'access_control')},
        'component': {k: c.get(k) for k in ('slug', 'file_format', 'filemask', 'enforced_checks')},
        'units': {s: {'state': u['state'], 'target': u['target'], 'flags': u.get('flags'),
                      'has_suggestion': u.get('has_suggestion')} for s, u in sorted(units(a).items())},
        'team_membership': members,
        'repository_needs_commit': a.get(component_path() + 'repository/', expect=200)[1].get('needs_commit'),
        'file_translations': file_translations(a),
    }


def at_baseline(s):
    problems = []
    if s['project'] != {'slug': PROJECT['slug'], 'translation_review': True, 'source_review': False, 'access_control': 100}:
        problems.append(f"project settings {s['project']}")
    if sorted(s['component'].get('enforced_checks') or []) != ENFORCED_CHECKS:
        problems.append(f"enforced_checks {s['component'].get('enforced_checks')}")
    if sorted(s['units']) != sorted(STRINGS):
        problems.append(f"units {sorted(s['units'])}")
    for src, u in s['units'].items():
        if u['state'] != 0 or any(u['target']) or u['has_suggestion']:
            problems.append(f'unit {src!r} not untranslated: {u}')
        if f'max-length:{MAX_LENGTH}' not in (u['flags'] or ''):
            problems.append(f"unit {src!r} flags {u['flags']!r}")
    for username, (_, team) in USERS.items():
        if s['team_membership'][username] != ([team] if team else []):
            problems.append(f"{username} teams {s['team_membership'][username]}")
    if s['repository_needs_commit']:
        problems.append('pending changes not yet written to the PO file')
    if s['file_translations'] != {k: '' for k in STRINGS}:
        problems.append(f"PO file translations {s['file_translations']}")
    return problems


def main(cmd):
    wait_api()
    log = []
    acc = ensure_users(log) if cmd in ('seed', 'reset') else read_env(ACCOUNTS)
    if 'ADMIN_TOKEN' not in acc:
        raise SystemExit('no local/sqe-accounts.env: run seed first')
    a = Api(acc['ADMIN_TOKEN'])
    if cmd in ('seed', 'reset'):
        restore_api(a, log, units_too=(cmd == 'reset'))
        print('\n'.join(log) or f'{cmd}: nothing to change')
    s = state(a)
    problems = at_baseline(s)
    print(json.dumps(s, indent=1, ensure_ascii=False))
    print('FIXTURE AT BASELINE' if not problems else 'NOT AT BASELINE:\n  ' + '\n  '.join(problems))
    return 0 if not problems else 1


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('seed', 'verify', 'reset'):
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
