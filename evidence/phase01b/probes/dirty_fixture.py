"""Phase 01B reset check (scratch): put the SQE fixture into a non-baseline state through the API."""
import sys

sys.path.insert(0, 'scripts')
import sqe_fixture as fx

acc = fx.read_env(fx.ACCOUNTS)
admin, tr, rv = fx.Api(acc['ADMIN_TOKEN']), fx.Api(acc['SQE_TRANSLATOR_TOKEN']), fx.Api(acc['SQE_REVIEWER_TOKEN'])
u = fx.units(admin)
tr.call('PATCH', f"/api/units/{u['Welcome']['id']}/", body={'target': ['Bienvenido'], 'state': 20}, expect=200)
rv.call('PATCH', f"/api/units/{u['Welcome']['id']}/", body={'target': ['Bienvenido'], 'state': 30}, expect=200)
tr.call('PATCH', f"/api/units/{u['Cancel']['id']}/", body={'target': ['Cancelar'], 'state': 10}, expect=200)
tr.call('PATCH', f"/api/units/{u['Save changes']['id']}/", body={'target': ['G' * 25], 'state': 20}, expect=200)
admin.call('PATCH', fx.project_path(), body={'translation_review': False}, expect=200)
admin.call('PATCH', fx.component_path(), body={'enforced_checks': []}, expect=200)
teams = fx.project_teams(admin)
admin.call('DELETE', '/api/users/sqe_translator/groups/', body={'group_id': teams['Translate']['id']}, expect=200)
admin.call('POST', '/api/users/sqe_translator/groups/', body={'group_id': teams['Review']['id']}, expect=200)
problems = fx.at_baseline(fx.state(admin))
print('fixture dirtied; baseline problems now:')
print('  ' + '\n  '.join(problems))
