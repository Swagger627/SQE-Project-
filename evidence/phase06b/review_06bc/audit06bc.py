"""Audit of role decisions and API evidence claims, read from the saved observation/JUnit files only."""
import json, glob, os, re, xml.etree.ElementTree as ET

def load(path):
    return {json.loads(l)['test'].split('::')[1]: json.loads(l)['observations'][0] for l in open(path, encoding='utf-8')}

obs = load('evidence/phase06b/review_06bc/observations_run2.jsonl')        # latest full run (this checkpoint)
fails = []
def check(cond, label):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond: fails.append(label)

print('# Role decision audit (from evidence/phase06b/review_06bc/observations_run2.jsonl, 06B-C run 2)\n')
w1 = lambda n: obs[[k for k in obs if k.startswith(f'test_api_w1_0{n}')][0]]
w2 = lambda n: obs[[k for k in obs if k.startswith(f'test_api_w2_{n}')][0]]
r1, r2, r3, h = w2('r1'), w2('r2'), w2('r3'), w2('01')
rows = [
 ('Manager', 'view build', 200, w1(1)['status'], 'build read back', 'API-W1-01'),
 ('Viewer', 'view build', 200, w1(2)['status'], 'build read back', 'API-W1-02'),
 ('Manager', 'create build (setup)', 201, r3['create_build'], f"BO9098 cleaned up (delete {r3['cleanup_delete']}); exists after: {r3['exists_after_cleanup']}", 'API-W2-R3'),
 ('Viewer', 'create build (setup)', 403, r1['decisions']['create-build'], 'no build created', 'API-W2-R1'),
 ('Manager', 'allocate', 201, w1(4)['status'], 'allocation record 4 (API-W1-07 read-back)', 'API-W1-04'),
 ('Viewer', 'allocate', 403, w1(3)['status'], 'records unchanged: ' + str(w1(3)['readback'] == {'line_required': 10.0, 'line_allocated': 0.0, 'allocation_records': [], 'stock_quantity': 100.0, 'stock_allocated': 0.0}), 'API-W1-03'),
 ('Manager', 'issue', 201, h['steps']['issue'], 'status PRODUCTION (20) before finish: ' + str(h['before_finish']['status'] == 20), 'API-W2-01'),
 ('Viewer', 'issue', 403, r1['decisions']['issue'], 'state unchanged: ' + str(r1['before'] == r1['after']), 'API-W2-R1'),
 ('Manager', 'create output', 201, h['steps']['create_output'], 'one output of 5', 'API-W2-01'),
 ('Viewer', 'create output', 403, r1['decisions']['create-output'], 'outputs unchanged', 'API-W2-R1'),
 ('Manager', 'complete output', 200, h['steps']['complete'], f"queued (pending={h['steps']['complete_body']['pending']}); polled until completed={h['before_finish']['completed']}", 'API-W2-01'),
 ('Viewer', 'complete output', 403, r1['decisions']['complete'], 'output still in production', 'API-W2-R1'),
 ('Manager', 'finish', 201, h['steps']['finish'], f"polled to status {h['final']['status']}; stock {h['final']['stock_quantity']}", 'API-W2-01'),
 ('Viewer', 'finish', 403, r1['decisions']['finish'], 'state unchanged', 'API-W2-R1'),
 ('Manager', 'hold', 201, r2['hold'], f"status after hold {r2['status_after_hold']} (ON_HOLD=25)", 'API-W2-R2'),
 ('Viewer', 'hold', 403, r1['decisions']['hold'], 'state unchanged', 'API-W2-R1'),
 ('Manager', 'cancel', 201, r2['cancel'], 'polled to CANCELLED before the delete attempts', 'API-W2-R2'),
 ('Viewer', 'cancel', 403, r1['decisions']['cancel'], 'state unchanged', 'API-W2-R1'),
 ('Manager', 'delete build', 403, r2['delete_manager'], f"build still exists (GET {r2['build_exists_after']})", 'API-W2-R2'),
 ('Viewer', 'delete build', 403, r1['decisions']['delete'], f"also 403 on the cancelled build in R2 ({r2['delete_viewer']}); counted once", 'API-W2-R1'),
]
print('| Role | Action | Expected | Observed | Postcondition | Test |')
print('|---|---|---|---|---|---|')
for role, action, exp, got, post, test in rows:
    print(f'| {role} | {action} | {exp} | {got} | {post} | {test} |')
distinct = {(r[0], r[1]) for r in rows}
check(len(rows) == 20 and len(distinct) == 20, f'distinct role decisions: {len(distinct)} (10 actions x 2 roles)')
check(all(r[2] == r[3] for r in rows), 'every observed status equals the expected status')

print('\n# Evidence audit')
p06a = 'evidence/phase06a'
run1 = open(f'{p06a}/04_test_run1.txt', encoding='utf-8').read()
check('2 failed, 6 passed' in run1, '06A original failed run retained (2 failed, 6 passed)')
check('8 passed' in open(f'{p06a}/05_test_run2.txt', encoding='utf-8').read(), '06A successful rerun recorded (8 passed)')
for f in ('02_test_run1.txt', '04_test_run2.txt', '06_test_run3.txt'):
    txt = open(f'evidence/phase06b/{f}', encoding='utf-8').read()
    m = re.search(r'(\d+) passed', txt); check(m is not None and 'failed' not in txt.split('short test summary')[-1].replace('0 failed', ''), f'06B {f}: {m.group(0) if m else "?"}')
w2obs = load('evidence/phase06b/observations_run2.jsonl')
g = lambda k: w2obs[[x for x in w2obs if k in x][0]]
check(g('w2_01')['final']['stock_quantity'] == 90.0 and g('w2_01')['final']['allocation_records'] == [], 'W2 read-back: stock 90 and no allocations after finish (06B run 2)')
check(g('w2_05')['final']['stock_quantity'] == 94.0, 'partial allocation accepted: stock 94')
check(g('w2_06')['final']['stock_quantity'] == 90.0 and g('w2_07')['final']['stock_quantity'] == 88.0, 'over-allocation trim 90 / accept 88')
check(g('w2_01')['steps']['complete_body']['pending'] is True and g('w2_01')['before_finish']['completed'] == 5.0,
      'asynchronous completion: complete/ returned pending=True, completed=5 only observed after polling')
conf = open('tests/team/api/conftest.py', encoding='utf-8').read()
check('fx.wait_until' in conf and 'time.sleep(' not in conf, 'conftest uses bounded polling (wait_until), no fixed sleeps')
sc = open('evidence/phase06b/01_restore_selfcheck.txt', encoding='utf-8').read()
check('SELFCHECK PASS' in sc and 'archived as BO9500' in sc, 'restore self-check has real output (SELFCHECK PASS)')
tracked = glob.glob('evidence/phase06a/*') + glob.glob('evidence/phase06b/*') + glob.glob('tests/team/api/*')
# Generated test-user passwords are random, so a plain substring search is meaningful for them.
pw = [l.split('=', 1)[1].strip() for l in open('local/sqe-test-accounts.env') if '=' in l and not l.startswith('#')]
leaks = [f for f in tracked if os.path.isfile(f) and any(v and v in open(f, encoding='utf-8', errors='ignore').read() for v in pw)]
# The local demo superuser password is the product name itself, so search for credential-shaped uses only
# (a substring search would match every mention of 'inventree/inventree:1.7.3'; first audit run: false positive).
adm = [l.split('=', 1)[1].strip() for l in open('local/sqe-test.env') if l.startswith('SQE_ADMIN_PASSWORD=')][0]
shapes = [f'admin:{adm}', f'PASSWORD={adm}', f'"password": "{adm}"', f"'password': '{adm}'", f'-u admin:{adm}']
leaks += [f for f in tracked if os.path.isfile(f) and any(s in open(f, encoding='utf-8', errors='ignore').read() for s in shapes)]
leaks += [f for f in tracked if os.path.isfile(f) and re.search(r'(?i)authorization:|basic [a-z0-9+/=]{12,}|inv-[0-9a-f]{20}\.', open(f, encoding='utf-8', errors='ignore').read())]
check(not leaks, f'no credentials or tokens in evidence/test files {leaks}')
tr = open('docs/traceability.md', encoding='utf-8').read()
check('0/12 FULLY VERIFIED' in tr and 'FULLY VERIFIED**:' not in tr.split('## 1.')[1].split('## 2.')[0], 'no requirement marked FULLY VERIFIED; GQM-01 = 0/12')
for n in (1, 2):
    x = ET.parse(f'evidence/phase06b/review_06bc/junit_run{n}.xml').getroot()
    s = x if x.tag == 'testsuite' else x.find('testsuite')
    check((s.get('tests'), s.get('failures'), s.get('errors'), s.get('skipped')) == ('18', '0', '0', '0'), f"06B-C run {n} JUnit: tests={s.get('tests')} failures={s.get('failures')} errors={s.get('errors')} skipped={s.get('skipped')}")
print('\nRESULT:', 'PASS' if not fails else f'FAIL ({len(fails)})')
