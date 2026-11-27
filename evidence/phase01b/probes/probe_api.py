"""Phase 01B API verification probe (scratch; output saved to evidence/phase01b/07_api_probe.txt).

Runs W1, W2 and the four business-rule probes as the real sqe_translator / sqe_reviewer accounts, reading
every unit back as admin after each request. Restores the fixture at the start and at the end.
"""
import json
import sys

sys.path.insert(0, 'scripts')
import sqe_fixture as fx

acc = fx.read_env(fx.ACCOUNTS)
admin, tr, rv = fx.Api(acc['ADMIN_TOKEN']), fx.Api(acc['SQE_TRANSLATOR_TOKEN']), fx.Api(acc['SQE_REVIEWER_TOKEN'])
anon = fx.Api('')
anon.call = (lambda orig: (lambda m, p, **kw: _anon(orig, m, p, **kw)))(anon.call)


def _anon(orig, method, path, **kw):
    import urllib.request, urllib.error
    req = urllib.request.Request(fx.BASE + path, method=method, headers={'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'null')


def reset():
    log = []
    fx.reset_units(admin, log)
    return log


U = {}


def unit(src):
    u = fx.units(admin)[src]
    U[src] = u['id']
    return u


def show(src):
    u = unit(src)
    tgt = [x if len(x) <= 40 else f'<{len(x)} chars>' for x in u['target']]
    return f"state={u['state']} target={tgt!r}"


def patch(who, name, src, target, state, note=''):
    body = {'target': [target]}
    if state is not None:
        body['state'] = state
    s, b = who.call('PATCH', f'/api/units/{U.get(src) or unit(src)["id"]}/', body=body)
    shown = target if len(target) <= 40 else f'<{len(target)} chars>'
    err = None if s == 200 else b
    print(f'  {name:<10} PATCH {src!r:<20} target={shown!r:<28} state={state!s:<5} -> {s} {json.dumps(err, ensure_ascii=False) if err else ""}')
    print(f'             read-back (admin): {show(src)}   {note}')
    return s


print('# reset before probing:', reset() or 'nothing to change')
for src in fx.STRINGS:
    unit(src)

print('\n## Access (GET the SQE translation)')
for name, who in (('anonymous', anon), ('translator', tr), ('reviewer', rv)):
    s, _ = who.call('GET', fx.translation_path())
    print(f'  {name:<10} GET {fx.translation_path()} -> {s}')

print('\n## W1 translate "Welcome" (translator)')
print('  before:', show('Welcome'))
patch(tr, 'translator', 'Welcome', 'Bienvenido', 20, '(expect 200, state 20)')
patch(tr, 'translator', 'Welcome', 'Bienvenido', 20, '(repeated identical request: expect 200, no change)')
print('  es units after repeat:', len(fx.units(admin)))

print('\n## W2 review "Welcome"')
patch(tr, 'translator', 'Welcome', 'Bienvenido', 30, '(BR-02: translator approves -> expect rejection)')
patch(rv, 'reviewer', 'Welcome', 'Bienvenido', 30, '(expect 200, state 30 approved)')
print('\n## BR-03 approved string protection ("Welcome" is approved)')
patch(tr, 'translator', 'Welcome', 'Bienvenida', 20, '(expect denial: only reviewers change approved strings)')
patch(tr, 'translator', 'Welcome', 'Bienvenido', 10, '(state-only change by translator: expect denial)')
patch(rv, 'reviewer', 'Welcome', 'Bienvenidos', 30, '(reviewer edits approved text, stays approved: expect 200, state 30)')
patch(rv, 'reviewer', 'Welcome', 'Bienvenidos', 20, '(reviewer un-approves to translated: expect 200, state 20)')
patch(rv, 'reviewer', 'Welcome', 'Te damos la bienvenida', 30, '(22 chars > max-length 20 requested as approved: enforced check)')

print('\n## W2 alternative: send back for editing ("Cancel")')
patch(tr, 'translator', 'Cancel', 'Cancelar', 20, '(translator translates)')
patch(rv, 'reviewer', 'Cancel', 'Cancelar', 10, '(reviewer marks needs editing: expect 200, state 10)')
patch(tr, 'translator', 'Cancel', 'Anular', 20, '(translator fixes it: expect 200, state 20)')

print('\n## BR-01 length ("Save changes", flag max-length:20, enforced check max-length)')
for n in (19, 20, 21):
    patch(tr, 'translator', 'Save changes', 'G' * n, 20, f'({n} chars)')
cap = 10 * (fx.MAX_LENGTH + 100)
patch(tr, 'translator', 'Save changes', 'Guardar', 20, '(back to a short valid text)')
for n in (cap - 1, cap, cap + 1):
    patch(tr, 'translator', 'Save changes', 'G' * n, 20, f'({n} chars; hard limit 10*(20+100) = {cap})')

print('\n## BR-04 text/state consistency ("Invalid input", translator)')
for target, state, note in (('', 20, 'empty text + translated'), ('Entrada', 0, 'text + untranslated'),
                            ('Entrada', 11, 'needs rewriting (set manually)'), ('Entrada', 12, 'needs checking (set manually)'),
                            ('Entrada', 5, 'unknown state'), ('Entrada', 100, 'read-only state'),
                            ('Entrada', None, 'state missing'), ('Entrada', 10, 'text + needs editing'),
                            ('Entrada no válida', 20, 'text + translated'), ('', 0, 'empty text + untranslated')):
    patch(tr, 'translator', 'Invalid input', target, state, f'({note})')

print('\n## BR-02 decision: review enabled (A) x reviewer permission (B), on "Account settings"')
patch(tr, 'translator', 'Account settings', 'Configuración', 20, '(prepare: translated)')
print('  A=True  B=False:'); patch(tr, 'translator', 'Account settings', 'Configuración', 30, '(expect rejection)')
print('  A=True  B=True :'); patch(rv, 'reviewer', 'Account settings', 'Configuración', 30, '(expect 200)')
patch(rv, 'reviewer', 'Account settings', 'Configuración', 20, '(back to translated)')
admin.call('PATCH', fx.project_path(), body={'translation_review': False}, expect=200)
print('  project translation_review -> False')
print('  A=False B=True :'); patch(rv, 'reviewer', 'Account settings', 'Configuración', 30, '(expect rejection: reviews turned off)')
print('  A=False B=False:'); patch(tr, 'translator', 'Account settings', 'Configuración', 30, '(expect rejection)')
admin.call('PATCH', fx.project_path(), body={'translation_review': True}, expect=200)
print('  project translation_review -> True (restored)')

print('\n# reset after probing:', reset())
print('# baseline problems:', fx.at_baseline(fx.state(admin)) or 'none (FIXTURE AT BASELINE)')
