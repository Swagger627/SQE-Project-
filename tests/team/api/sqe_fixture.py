"""Deterministic SQE test fixture for the InvenTree 1.7.3 Build Order API tests (W1, W2).

Creates (if missing) and restores (always) a minimal, identifiable data set through the REST API:

    roles      groups "SQE Production Manager" (build: view/add/change) and
               "SQE Production Viewer" (build: view); both also part/stock/location: view
    users      sqe_manager, sqe_viewer   (passwords generated once, kept in the ignored local/ folder)
    location   "SQE Test Location"
    parts      SQE-ASM-001 "SQE Assembly" (assembly), SQE-CMP-001 "SQE Component" (untracked component)
    BOM        1 line: 2 x SQE-CMP-001 per SQE-ASM-001 (not consumable, not optional)
    stock      SQE-CMP-001 batch "SQE-W1": 100 and batch "SQE-W2": 100, at SQE Test Location
    unrelated  SQE-CMP-099 "SQE Unrelated Component" with batch "SQE-X": 10 (not in the BOM; used only as
               the "stock item of another part" invalid class, FR-04; never successfully allocated)
    builds     BO9001 (W1 allocation tests), BO9002 (reserved for W2): 5 x SQE-ASM-001 each,
               status PENDING, no outputs, no allocations -> required component quantity = 10

Commands (run inside the test container, see scripts/run_api_tests.ps1):
    python tests/team/api/sqe_fixture.py seed      # create missing records, then restore
    python tests/team/api/sqe_fixture.py restore   # restore quantities/allocations/build state only
        (a COMPLETE fixture build is renamed into the archive range BO9500+; others are cancelled and deleted)
    python tests/team/api/sqe_fixture.py verify    # print the fixture state, exit 1 if not at baseline

Environment:
    SQE_BASE_URL         InvenTree base URL (container: http://inventree-server:8000)
    SQE_ADMIN_USER       superuser used only for setup/restore  } from local/sqe-test.env
    SQE_ADMIN_PASSWORD                                          } (ignored by Git)
    SQE_ACCOUNTS_FILE    where generated test-user passwords are kept (default local/sqe-test-accounts.env)

Only records identified by the SQE names/IPNs/batches/references above are created or changed.
"""

import json
import os
import secrets
import sys
import time

import requests

BASE_URL = os.environ.get('SQE_BASE_URL', 'http://localhost').rstrip('/')
ACCOUNTS_FILE = os.environ.get('SQE_ACCOUNTS_FILE', 'local/sqe-test-accounts.env')

LOCATION = 'SQE Test Location'
ASSEMBLY = {'IPN': 'SQE-ASM-001', 'name': 'SQE Assembly', 'assembly': True, 'component': False}
COMPONENT = {'IPN': 'SQE-CMP-001', 'name': 'SQE Component', 'assembly': False, 'component': True}
BOM_QTY = 2
STOCK = {'W1': ('SQE-W1', 100), 'W2': ('SQE-W2', 100)}
UNRELATED = {'IPN': 'SQE-CMP-099', 'name': 'SQE Unrelated Component', 'assembly': False, 'component': True}
UNRELATED_STOCK = ('SQE-X', 10)
BUILDS = {'W1': ('BO9001', 'SQE fixture W1 allocation'), 'W2': ('BO9002', 'SQE fixture W2 completion')}
BUILD_QTY = 5
PENDING, CANCELLED, COMPLETE = 10, 30, 40

READ_ONLY = (1, 0, 0, 0)
ROLES = {
    'SQE Production Manager': {'build': (1, 1, 1, 0), 'part': READ_ONLY, 'stock': READ_ONLY, 'stock_location': READ_ONLY},
    'SQE Production Viewer': {'build': READ_ONLY, 'part': READ_ONLY, 'stock': READ_ONLY, 'stock_location': READ_ONLY},
}
USERS = {'sqe_manager': 'SQE Production Manager', 'sqe_viewer': 'SQE Production Viewer'}


class Api:
    """Minimal JSON client using HTTP Basic auth (credentials are never logged)."""

    def __init__(self, user, password):
        self.s = requests.Session()
        self.s.auth = (user, password)
        self.s.headers['Accept'] = 'application/json'

    def call(self, method, path, data=None, expect=None):
        r = self.s.request(method, BASE_URL + path, json=data, timeout=60)
        body = r.json() if r.content and 'json' in r.headers.get('content-type', '') else None
        if expect is not None and r.status_code not in (expect if isinstance(expect, tuple) else (expect,)):
            raise RuntimeError(f'{method} {path} -> {r.status_code}: {json.dumps(body)[:300]}')
        return r.status_code, body

    def get(self, path, **kw): return self.call('GET', path, **kw)
    def post(self, path, data, **kw): return self.call('POST', path, data, **kw)
    def patch(self, path, data, **kw): return self.call('PATCH', path, data, **kw)
    def put(self, path, data, **kw): return self.call('PUT', path, data, **kw)
    def delete(self, path, **kw): return self.call('DELETE', path, **kw)

    def items(self, path):
        _, body = self.get(path, expect=200)
        return body['results'] if isinstance(body, dict) and 'results' in body else body


def admin():
    try:
        return Api(os.environ['SQE_ADMIN_USER'], os.environ['SQE_ADMIN_PASSWORD'])
    except KeyError:
        sys.exit('SQE_ADMIN_USER / SQE_ADMIN_PASSWORD not set (see tests/team/api/sqe-test.env.example)')


def load_accounts():
    accounts = {}
    if os.path.exists(ACCOUNTS_FILE):
        for line in open(ACCOUNTS_FILE, encoding='utf-8'):
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                accounts[k] = v
    return accounts


def user_client(username):
    """Client for a seeded test user (password read from the ignored accounts file)."""
    pw = load_accounts().get(username)
    if not pw:
        raise RuntimeError(f'no password for {username} in {ACCOUNTS_FILE}; run the seed first')
    return Api(username, pw)


# ---------------------------------------------------------------- roles and users
def ensure_roles(a):
    gids = {}
    for name, perms in ROLES.items():
        found = [g for g in a.items('/api/user/group/?limit=100') if g['name'] == name]
        gid = found[0]['pk'] if found else a.post('/api/user/group/', {'name': name}, expect=201)[1]['pk']
        gids[name] = gid
        for rs in a.items(f'/api/user/ruleset/?group={gid}&limit=100'):
            want = dict(zip(('can_view', 'can_add', 'can_change', 'can_delete'), map(bool, perms.get(rs['name'], (0, 0, 0, 0)))))
            if any(rs[k] != v for k, v in want.items()):
                a.patch(f"/api/user/ruleset/{rs['pk']}/", want, expect=200)
    return gids


def ensure_users(a, gids):
    accounts = load_accounts()
    for username, group in USERS.items():
        found = [u for u in a.items(f'/api/user/?search={username}&limit=100') if u['username'] == username]
        if found:
            uid = found[0]['pk']
        else:
            uid = a.post('/api/user/', {'username': username, 'first_name': 'SQE', 'last_name': username,
                                        'email': f'{username}@example.test', 'is_active': True}, expect=201)[1]['pk']
        a.patch(f'/api/user/{uid}/', {'group_ids': [gids[group]], 'is_active': True}, expect=200)
        accounts.setdefault(username, secrets.token_urlsafe(16))
        # Passwords are applied through the superuser set-password endpoint (user creation ignores them).
        a.put(f'/api/user/{uid}/set-password/', {'password': accounts[username], 'override_warning': True}, expect=200)
    os.makedirs(os.path.dirname(ACCOUNTS_FILE) or '.', exist_ok=True)
    with open(ACCOUNTS_FILE, 'w', encoding='utf-8') as f:
        f.write('# Generated by tests/team/api/sqe_fixture.py - local test accounts only, never commit\n')
        for k, v in sorted(accounts.items()):
            f.write(f'{k}={v}\n')


# ---------------------------------------------------------------- data records
def find_part(a, ipn):
    found = [p for p in a.items(f'/api/part/?IPN={ipn}&limit=100') if p.get('IPN') == ipn]
    return found[0] if found else None


def ensure_data(a):
    locs = [l for l in a.items(f'/api/stock/location/?name={LOCATION}&limit=100') if l['name'] == LOCATION]
    loc = locs[0]['pk'] if locs else a.post('/api/stock/location/', {'name': LOCATION, 'description': 'SQE synthetic fixture'}, expect=201)[1]['pk']

    parts = {}
    for spec in (ASSEMBLY, COMPONENT):
        p = find_part(a, spec['IPN']) or a.post('/api/part/', {**spec, 'description': 'SQE synthetic fixture', 'active': True, 'trackable': False}, expect=201)[1]
        parts[spec['IPN']] = p['pk']
    asm, cmp_ = parts[ASSEMBLY['IPN']], parts[COMPONENT['IPN']]

    bom = [b for b in a.items(f'/api/bom/?part={asm}&limit=100') if b['sub_part'] == cmp_]
    if not bom:
        a.post('/api/bom/', {'part': asm, 'sub_part': cmp_, 'quantity': BOM_QTY, 'optional': False, 'consumable': False}, expect=201)
    elif float(bom[0]['quantity']) != BOM_QTY or bom[0].get('consumable'):
        a.patch(f"/api/bom/{bom[0]['pk']}/", {'quantity': BOM_QTY, 'consumable': False}, expect=200)

    for batch, qty in STOCK.values():
        if not [s for s in a.items(f'/api/stock/?part={cmp_}&batch={batch}&limit=100') if s['batch'] == batch]:
            a.post('/api/stock/', {'part': cmp_, 'quantity': qty, 'location': loc, 'batch': batch}, expect=201)

    for ref, title in BUILDS.values():
        if not get_build(a, ref):
            a.post('/api/build/', {'part': asm, 'quantity': BUILD_QTY, 'reference': ref, 'title': title}, expect=201)
    other = find_part(a, UNRELATED['IPN']) or a.post('/api/part/', {**UNRELATED, 'description': 'SQE synthetic fixture (not in any BOM)', 'active': True, 'trackable': False}, expect=201)[1]
    batch, qty = UNRELATED_STOCK
    if not [s for s in a.items(f"/api/stock/?part={other['pk']}&batch={batch}&limit=100") if s['batch'] == batch]:
        a.post('/api/stock/', {'part': other['pk'], 'quantity': qty, 'location': loc, 'batch': batch}, expect=201)
    return {'location': loc, 'assembly': asm, 'component': cmp_}


def unrelated_stock_item(a):
    """In-stock item of a part that is not in the SQE BOM (invalid stock_item class for FR-04)."""
    other = find_part(a, UNRELATED['IPN'])
    batch = UNRELATED_STOCK[0]
    found = [s for s in a.items(f"/api/stock/?part={other['pk']}&batch={batch}&in_stock=true&limit=100") if s['batch'] == batch] if other else []
    return min(found, key=lambda s: s['pk']) if found else None


def get_build(a, ref):
    found = [b for b in a.items(f'/api/build/?reference={ref}&limit=100') if b['reference'] == ref]
    return found[0] if found else None


def output_count(a, build_pk):
    """Build outputs are stock items whose `build` is this build order (in production or completed)."""
    return len(a.items(f'/api/stock/?build={build_pk}&limit=500'))


def stock_item(a, key):
    """The fixture's original stock item for this batch.

    Finishing a build can split the consumed quantity off into a new, not-in-stock item with the same
    batch, so the original is the lowest-pk item of the batch that is still in stock.
    """
    batch = STOCK[key][0]
    cmp_ = find_part(a, COMPONENT['IPN'])['pk']
    found = [s for s in a.items(f'/api/stock/?part={cmp_}&batch={batch}&in_stock=true&limit=500') if s['batch'] == batch]
    return min(found, key=lambda s: s['pk'])


def wait_status(a, pk, status, timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if a.get(f'/api/build/{pk}/', expect=200)[1]['status'] == status:
            return
        time.sleep(0.5)
    raise RuntimeError(f'build {pk} did not reach status {status} within {timeout}s')


ARCHIVE_TITLE = 'SQE archived fixture run'
ARCHIVE_FIRST = 9500   # completed fixture builds are renamed into BO9500..BO9999
# Completed builds cannot be removed through the API (only CANCELLED builds may be deleted and no
# transition leaves COMPLETE), so archives accumulate (5 per API suite run). They are capped: once
# ARCHIVE_CAP is reached, restore stops with an explicit message asking for the documented full reset
# (docs/environment.md section 1) instead of silently growing or running out of references.
ARCHIVE_CAP = 100


def archived_refs(a):
    return {x['reference'] for x in a.items(f'/api/build/?search={ARCHIVE_TITLE}&limit=1000')
            if x['title'].startswith(ARCHIVE_TITLE)}


def require_sqe_build(a, b):
    """Refuse to touch anything that is not one of our fixture builds."""
    asm = find_part(a, ASSEMBLY['IPN'])['pk']
    refs = {ref for ref, _ in BUILDS.values()}
    if b['part'] != asm or b['reference'] not in refs or not b['title'].startswith('SQE'):
        raise RuntimeError(f"refusing to modify build {b['pk']} ({b['reference']}): not an SQE fixture build")


def archive_completed(a, b):
    """A COMPLETE build cannot be cancelled or deleted through the API (build/api.py L417-424), but its
    reference can be edited. Rename it into the SQE archive range so the fixture reference is free again."""
    used = archived_refs(a)
    if len(used) >= ARCHIVE_CAP:
        raise RuntimeError(f'{len(used)} archived SQE fixture builds reached the cap of {ARCHIVE_CAP}: run the full '
                           'reset in docs/environment.md section 1, then `run_api_tests.ps1 seed`')
    n = next((i for i in range(ARCHIVE_FIRST, 10000) if f'BO{i}' not in used and not get_build(a, f'BO{i}')), None)
    if n is None:
        raise RuntimeError('no free archive reference in BO9500..BO9999: run the full reset (docs/environment.md section 1)')
    a.patch(f"/api/build/{b['pk']}/", {'reference': f'BO{n}', 'title': f"{ARCHIVE_TITLE} ({b['reference']})"}, expect=200)
    return f'BO{n}'


# ---------------------------------------------------------------- restore
def restore(a, keys=('W1', 'W2'), log=None):
    """Return the fixture builds and stock to the baseline (no database reset needed).

    COMPLETE builds are archived (renamed); CANCELLED ones are deleted; other non-baseline builds are
    cancelled (waiting for the deferred status change) and then deleted. Each action is logged.
    """
    log = log if log is not None else []
    asm = find_part(a, ASSEMBLY['IPN'])['pk']
    for key in keys:
        ref, title = BUILDS[key]
        b = get_build(a, ref)
        if b and (b['status'] != PENDING or output_count(a, b['pk']) or b.get('completed') or float(b['quantity']) != BUILD_QTY):
            require_sqe_build(a, b)
            if b['status'] == COMPLETE:
                log.append(f"{ref}: COMPLETE -> archived as {archive_completed(a, b)}")
            else:
                if b['status'] != CANCELLED:
                    a.post(f"/api/build/{b['pk']}/cancel/", {'remove_allocated_stock': False, 'remove_incomplete_outputs': True}, expect=201)
                    wait_status(a, b['pk'], CANCELLED)
                    log.append(f"{ref}: status {b['status']} -> cancelled")
                a.delete(f"/api/build/{b['pk']}/", expect=204)
                log.append(f"{ref}: deleted (pk {b['pk']})")
            b = None
        if not b:
            a.post('/api/build/', {'part': asm, 'quantity': BUILD_QTY, 'reference': ref, 'title': title}, expect=201)
            b = get_build(a, ref)
            log.append(f"{ref}: re-created (pk {b['pk']})")
        allocations = a.items(f"/api/build/item/?build={b['pk']}&limit=500")
        for item in allocations:
            a.delete(f"/api/build/item/{item['pk']}/", expect=204)
        if allocations:
            log.append(f"{ref}: removed {len(allocations)} allocation record(s) totalling {sum(float(i['quantity']) for i in allocations)}")
        s = stock_item(a, key)
        if not s['batch'].startswith('SQE-') or s['part'] != find_part(a, COMPONENT['IPN'])['pk']:
            raise RuntimeError(f"refusing to re-count stock item {s['pk']}: not an SQE fixture item")
        if float(s['quantity']) != STOCK[key][1]:
            a.post('/api/stock/count/', {'items': [{'pk': s['pk'], 'quantity': STOCK[key][1]}], 'notes': 'SQE fixture restore'}, expect=201)
            log.append(f"{s['batch']}: re-counted {float(s['quantity'])} -> {STOCK[key][1]}")
    return log


def state(a):
    """Snapshot of the fixture, used by `verify` and saved as evidence (no credentials)."""
    out = {}
    for key in ('W1', 'W2'):
        ref = BUILDS[key][0]
        b = get_build(a, ref)
        lines = a.items(f"/api/build/line/?build={b['pk']}&limit=100") if b else []
        allocs = a.items(f"/api/build/item/?build={b['pk']}&limit=500") if b else []
        s = stock_item(a, key)
        out[key] = {
            'build': ref, 'status': b and b['status'], 'quantity': b and float(b['quantity']),
            'outputs': b and output_count(a, b['pk']), 'lines': [{'required': float(l['quantity']), 'allocated': float(l['allocated'])} for l in lines],
            'allocations': len(allocs), 'stock_batch': s['batch'], 'stock_quantity': float(s['quantity']), 'stock_allocated': float(s.get('allocated') or 0),
        }
    groups = {g['name'] for g in a.items('/api/user/group/?limit=100')}
    u = unrelated_stock_item(a)
    out['unrelated_stock'] = {'batch': u['batch'], 'quantity': float(u['quantity']), 'allocated': float(u.get('allocated') or 0)} if u else None
    out['roles_present'] = sorted(set(ROLES) & groups)
    out['users_present'] = sorted(u['username'] for u in a.items('/api/user/?search=sqe_&limit=100') if u['username'] in USERS)
    return out


def at_baseline(s):
    ok = s['roles_present'] == sorted(ROLES) and s['users_present'] == sorted(USERS)
    ok &= s.get('unrelated_stock') == {'batch': UNRELATED_STOCK[0], 'quantity': float(UNRELATED_STOCK[1]), 'allocated': 0.0}
    for key in ('W1', 'W2'):
        w = s[key]
        ok &= (w['status'] == PENDING and w['quantity'] == BUILD_QTY and not w['outputs'] and w['allocations'] == 0
               and w['lines'] == [{'required': BUILD_QTY * BOM_QTY, 'allocated': 0.0}]
               and w['stock_quantity'] == STOCK[key][1] and w['stock_allocated'] == 0)
    return ok


def wait_until(fn, what, timeout=60, interval=0.5):
    """Bounded polling for asynchronous (background-worker) results; returns the first truthy value."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        value = fn()
        if value:
            return value
        time.sleep(interval)
    raise TimeoutError(f'timed out after {timeout}s waiting for: {what}')


def sqe_counts(a):
    """Counts of fixture records, to show restore creates no duplicates."""
    refs = {ref: len([b for b in a.items(f'/api/build/?reference={ref}&limit=100') if b['reference'] == ref]) for ref, _ in BUILDS.values()}
    archived = len(archived_refs(a))
    return {'fixture_builds': refs, 'archived_builds': archived}


def selfcheck(a):
    """Drive BO9002 into issued, completed and cancelled states (sequentially, never overlapping),
    restoring after each, and check the fixture returns to the baseline without duplicates."""
    results, ok = [], True
    loc = [l for l in a.items(f'/api/stock/location/?name={LOCATION}&limit=100') if l['name'] == LOCATION][0]['pk']
    for scenario in ('issued', 'completed', 'cancelled'):
        restore(a, keys=('W2',))
        b = get_build(a, BUILDS['W2'][0])
        pk = b['pk']
        if scenario in ('issued', 'cancelled', 'completed'):
            a.post(f'/api/build/{pk}/issue/', {}, expect=201)
            wait_status(a, pk, 20)
        if scenario == 'completed':
            line = a.items(f'/api/build/line/?build={pk}&limit=100')[0]['pk']
            a.post(f'/api/build/{pk}/allocate/', {'items': [{'build_line': line, 'stock_item': stock_item(a, 'W2')['pk'], 'quantity': 10}]}, expect=201)
            out = a.post(f'/api/build/{pk}/create-output/', {'quantity': BUILD_QTY}, expect=201)[1][0]['pk']
            a.post(f'/api/build/{pk}/complete/', {'outputs': [{'output': out}], 'location': loc}, expect=(200, 201))
            wait_until(lambda: a.get(f'/api/build/{pk}/', expect=200)[1]['completed'] == BUILD_QTY, 'output completion')
            a.post(f'/api/build/{pk}/finish/', {}, expect=201)
            wait_status(a, pk, COMPLETE)
        if scenario == 'cancelled':
            a.post(f'/api/build/{pk}/cancel/', {}, expect=201)
            wait_status(a, pk, CANCELLED)
        before = {'status': a.get(f'/api/build/{pk}/', expect=200)[1]['status'], 'stock': float(stock_item(a, 'W2')['quantity'])}
        log = restore(a, keys=('W2',))
        s = state(a)
        good = at_baseline(s) and sqe_counts(a)['fixture_builds'] == {r: 1 for r, _ in BUILDS.values()}
        ok &= good
        results.append({'scenario': scenario, 'before_restore': before, 'restore_actions': log,
                        'after_restore_W2': s['W2'], 'counts': sqe_counts(a), 'at_baseline': good})
    print(json.dumps(results, indent=1))
    print('SELFCHECK PASS' if ok else 'SELFCHECK FAIL')
    return 0 if ok else 1


def main(cmd):
    if cmd == 'selfcheck':
        return selfcheck(admin())
    a = admin()
    if cmd == 'seed':
        ensure_users(a, ensure_roles(a))
        ensure_data(a)
        print('\n'.join(restore(a)) or 'restore: nothing to change')
    elif cmd == 'restore':
        print('\n'.join(restore(a)) or 'restore: nothing to change')
    elif cmd != 'verify':
        sys.exit(f'unknown command {cmd!r}; use seed, restore, verify or selfcheck')
    s = state(a)
    print(json.dumps(s, indent=1))
    ok = at_baseline(s)
    print(f'archived SQE fixture runs: {len(archived_refs(a))} (cap {ARCHIVE_CAP}; full reset clears them)')
    print('FIXTURE AT BASELINE' if ok else 'FIXTURE NOT AT BASELINE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else 'verify'))
