"""Role checks not covered by 07 (scratch probe; fixture reset afterwards).

Run for 10_role_probe.txt as an inline script with exactly this code: python -I -B -X utf8 <this file>.
"""
import sys, json, urllib.request, urllib.error
sys.path.insert(0, 'scripts'); import sqe_fixture as fx
acc = fx.read_env(fx.ACCOUNTS)
admin, tr, rv = (fx.Api(acc[k]) for k in ('ADMIN_TOKEN', 'SQE_TRANSLATOR_TOKEN', 'SQE_REVIEWER_TOKEN'))
u = fx.units(admin)
def anon(method, path, body=None):
    req = urllib.request.Request(fx.BASE + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={'Accept': 'application/json', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
iid = u['Invalid input']['id']
print('anonymous  PATCH unit (translate)            ->', anon('PATCH', f'/api/units/{iid}/', {'target': ['X'], 'state': 20}), '| read-back', fx.units(admin)['Invalid input']['state'])
print('reviewer   PATCH untranslated unit, state 20 ->', rv.call('PATCH', f'/api/units/{iid}/', body={'target': ['Entrada no válida'], 'state': 20})[0], '| read-back', fx.units(admin)['Invalid input']['state'])
print('translator PATCH translated unit, state 10   ->', tr.call('PATCH', f'/api/units/{iid}/', body={'target': ['Entrada no válida'], 'state': 10})[0], '| read-back', fx.units(admin)['Invalid input']['state'])
print('translator DELETE unit                       ->', tr.call('DELETE', f'/api/units/{iid}/')[0], '| units', len(fx.units(admin)))
print('translator PATCH project settings            ->', tr.call('PATCH', fx.project_path(), body={'translation_review': False})[0], '| review', admin.get(fx.project_path())[1]['translation_review'])
print('reviewer   PATCH project settings            ->', rv.call('PATCH', fx.project_path(), body={'translation_review': False})[0], '| review', admin.get(fx.project_path())[1]['translation_review'])
log = []; fx.reset_units(admin, log); print('reset:', log); print('baseline problems:', fx.at_baseline(fx.state(admin)) or 'none')
