"""Documentation consistency check (Phase 05B checker, extended in Phase 05C). Run from the repo root."""
import re, os, glob
from collections import defaultdict

out = []
def say(*a): out.append(' '.join(str(x) for x in a))
fails = []
def check(cond, label):
    say(('PASS ' if cond else 'FAIL ') + label)
    if not cond: fails.append(label)

files = sorted(glob.glob('docs/*.md')) + ['README.md']
docs = {p.replace(os.sep, '/'): open(p, encoding='utf-8').read() for p in files}
req, br, rr = docs['docs/requirements.md'], docs['docs/business-rules.md'], docs['docs/risk-register.md']
tr, es, rc, tp, pl = (docs['docs/traceability.md'], docs['docs/estimation.md'], docs['docs/release-criteria.md'],
                      docs['docs/test-plan.md'], docs['docs/progress-log.md'])

# Requirements, workflows, rules, roles
frs = re.findall(r'^\| (FR-\d\d) \| (W\d) \|', req, re.M)
per = defaultdict(int)
for _, w in frs: per[w] += 1
check(len(frs) == 12 and per['W1'] >= 3 and per['W2'] >= 3, f'functional requirements: {len(frs)} (W1 {per["W1"]}, W2 {per["W2"]})')
check(sorted(set(w for _, w in frs)) == ['W1', 'W2'], 'exactly 2 connected workflows (W1, W2)')
brs = re.findall(r'^## (BR-0\d):', br, re.M)
check(brs == ['BR-01', 'BR-02', 'BR-03', 'BR-04'], f'business rules: {brs}')
check('L762' in br and 'and not value' in br, 'BR-02 names a real source decision (serializers.py L762)')
roles = sorted(set(re.findall(r'\*\*SQE Production (Manager|Viewer)\*\*', req)))
check(roles == ['Manager', 'Viewer'], f'roles defined: {roles}')

# Risks: scores, levels, matrix
rows = re.findall(r'^\| (P[RJ]-\d\d) \|(?:[^|\n]*\|){3,}? (\d) \| (\d) \| (\d+) \| (Low|Medium|High|Critical) \|', rr, re.M)
lvl = lambda s: 'Critical' if s >= 16 else 'High' if s >= 10 else 'Medium' if s >= 5 else 'Low'
ids = [r[0] for r in rows]
check(len(set(ids)) == len(ids), f'risk IDs unique ({len(ids)})')
check(sum(i.startswith('PR') for i in ids) == 10 and sum(i.startswith('PJ') for i in ids) == 4,
      f'product risks {sum(i.startswith("PR") for i in ids)} (>= 8), project risks {sum(i.startswith("PJ") for i in ids)} (>= 2)')
bad = [i for i, l, im, s, lv in rows if int(l) * int(im) != int(s) or lvl(int(s)) != lv]
check(not bad, f'5x5 scores = L x I and levels consistent {bad}')
mat = rr[rr.index('## 2. 5'):rr.index('## 3.')]
mis = [i for i, l, im, s, lv in rows
       if i not in [x for x in mat.splitlines() if x.startswith(f'| **{l}** |')][0].split('|')[1 + int(im)]]
check(not mis, f'every risk placed in the correct matrix cell {mis}')
top = sorted(((int(s), i) for i, _, _, s, _ in rows), reverse=True)
say('     top scores:', top[:4])

# References and links
valid = {'FR': {f'FR-{n:02d}' for n in range(1, 13)}, 'BR': {f'BR-0{n}' for n in range(1, 5)},
         'RISK': set(ids), 'CD': {f'CD-{n:02d}' for n in range(1, 13)}}
unknown, broken = [], []
for p, t in docs.items():
    unknown += [(p, x) for x in set(re.findall(r'\bFR-\d\d\b', t)) - valid['FR']]
    unknown += [(p, x) for x in set(re.findall(r'\bBR-\d\d\b', t)) - valid['BR']]
    unknown += [(p, x) for x in set(re.findall(r'\bP[RJ]-\d\d\b', t)) - valid['RISK']]
    unknown += [(p, x) for x in set(re.findall(r'\bCD-\d\d\b', t)) - valid['CD']]
    base = os.path.dirname(p)
    for link, anchor in re.findall(r'\]\(([^)#:\s]+)(#[^)]*)?\)', t):
        target = os.path.normpath(os.path.join(base, link))
        if not os.path.exists(target): broken.append((p, link)); continue
        if anchor and target.endswith('.md'):
            f = open(target, encoding='utf-8').read()
            heads = ['#' + re.sub(r'[^\w\- ]', '', h.lower()).strip().replace(' ', '-') for h in re.findall(r'^#+ (.+)$', f, re.M)]
            if anchor not in heads: broken.append((p, link + anchor))
check(not unknown, f'all FR/BR/risk/CD IDs defined {unknown}')
check(not broken, f'all relative links and anchors resolve {broken}')

# Traceability and coverage claims
rtm = re.findall(r'^\| (FR-\d\d) \| (W\d) \| [^|]* \| ([^|]*) \| [^|]* \| ([^|]*) \| ([^|]*) \|(?:[^|]*\|){3} ([^|]*) \|$', tr, re.M)
check(len(rtm) == 12, f'traceability rows: {len(rtm)}')
check(all(re.search(r'P[RJ]-\d\d', r[2]) and r[3].strip() and r[4].strip() for r in rtm), 'every FR has risk, technique and level')
status = {r[0]: ('FULLY VERIFIED' if 'FULLY VERIFIED' in r[5] else 'PARTIALLY TESTED' if 'PARTIALLY TESTED' in r[5]
                 else 'NOT TESTED' if 'NOT TESTED' in r[5] else '??') for r in rtm}
say('     statuses:', {s: sum(1 for v in status.values() if v == s) for s in sorted(set(status.values()))})
check(status.get('FR-03') == 'PARTIALLY TESTED' and '??' not in status.values(), 'FR-03 PARTIALLY TESTED; every FR has a defined status')
check('0/12 FULLY VERIFIED' in tr and 'Fully verified 0/12' in pl, 'GQM-01 reported as 0/12 fully verified (traceability, progress log)')
check(not re.search(r'[Pp]assing 1/12|GQM-01: 1/12', ''.join(docs.values())), 'no remaining 1/12 coverage claim')
check('FULLY VERIFIED' in rc, 'RC-01 uses FULLY VERIFIED coverage')

# Estimation
est = re.findall(r'^\| (EST-\d\d) \|[^|]*\| ([^|]*) \| (\d+) \| (\d+) \| (\d+) \| ([\d.]+) \|', es, re.M)
O = sum(int(o) for _, _, o, _, _, _ in est); M = sum(int(m) for *_, m, _, _ in [(a, b, c, d, e, f) for a, b, c, d, e, f in est]); P = sum(int(p) for *_, p, _ in [(a, b, c, d, e, f) for a, b, c, d, e, f in est])
E = sum((int(o) + 4 * int(m) + int(p)) / 6 for _, _, o, m, p, _ in est)
pert_bad = [i for i, _, o, m, p, e in est if abs((int(o) + 4 * int(m) + int(p)) / 6 - float(e)) > 0.051]
check(len(est) == 14 and not pert_bad, f'14 PERT rows correct {pert_bad}')
check((O, M, P) == (150, 237, 391) and abs(E - 248.17) < 0.01, f'totals O={O} M={M} P={P} E={E:.2f}')
own = defaultdict(float)
for i, owner, o, m, p, e in est: own[owner.strip()] += (int(o) + 4 * int(m) + int(p)) / 6
say('     owner sums:', {k: round(v, 2) for k, v in own.items()}, '| sum', round(sum(own.values()), 2))
check(abs(sum(own.values()) - E) < 0.01, 'owner allocations sum to the PERT total')
check('PROVISIONAL SCHEDULE' in tp, 'schedule marked PROVISIONAL')
check(es.count('NOT RECORDED') >= 1 and pl.count('NOT RECORDED') >= 1, 'past effort marked NOT RECORDED')

# Release criteria
rcl = [l for l in rc.splitlines() if l.startswith('| **RC-')]
check(len(rcl) == 3, f'release criteria: {len(rcl)}')
check(all(l.rstrip().endswith('| PENDING | PENDING |') for l in rcl), 'all release-criterion actuals PENDING')
check('PR-01' in rcl[1] and 'PR-03' in rcl[0], 'RC-01 tied to PR-03 and RC-02 tied to PR-01 (highest product risks)')
check(all(re.search(r'\d', l.split('|')[4]) for l in rcl), 'every RC has a quantitative target')
check(all(l.split('|')[5].strip() and l.split('|')[6].strip() for l in rcl), 'every RC has a measurement method and evidence source')
check('DC-01' in rc, 'known finish/cancel issue (DC-01) disclosed in the release decision')
check(len(re.findall(r'^\| G-0\d \|', rc, re.M)) == 9, 'mandatory gates G-01..G-09 kept separate from RCs')

# Mandatory test-plan sections
secs = re.findall(r'^## ([A-Q])\. ', tp, re.M)
check(secs == list('ABCDEFGHIJKLMNOPQ'), f'test plan sections A-Q present ({"".join(secs)})')
for kw in ('Entry criteria', 'Exit criteria', 'Suspension criteria', 'Resumption criteria'):
    check(f'## ' in tp and kw in tp, f'test plan contains "{kw}"')
check(all(g in pl for g in ('GQM-01', 'GQM-02', 'GQM-03', 'Control actions')), 'GQM metrics and control actions in the progress log')
check('PROVISIONAL' in tr, 'function inventory marked PROVISIONAL')

say('')
say('RESULT:', 'PASS' if not fails else f'FAIL ({len(fails)})')
print('\n'.join(out))
