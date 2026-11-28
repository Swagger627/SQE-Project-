"""Consistency checks for the project documents (standard library only).

    python scripts/check_docs.py

Checks: risk scores and bands; PERT expected values, standard deviations and totals; every FR/BR/PR/PJ/OBS/F
identifier used in docs/ is defined; the function-inventory line ranges in test-basis.md match the pinned source
(scripts/source_inventory.py); no formal test status other than NOT TESTED while no tests exist; local
Markdown links point to existing files. Exit code 0 = all checks pass.
"""

import math
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DOCS = os.path.join(ROOT, 'docs')
problems = []


def read(name):
    return open(os.path.join(DOCS, name), encoding='utf-8').read()


def rows(text, first_col):
    """Markdown table rows whose first cell matches the regex first_col."""
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if line.startswith('|') and re.fullmatch(first_col, cells[0]):
            out.append(cells)
    return out


def band(score):
    return 'Low' if score <= 4 else 'Medium' if score <= 9 else 'High' if score <= 16 else 'Critical'


# 1. risk scores (section 1 and 2 tables: ID, ..., L, I, Score, Level are the last four cells)
risk = read('risk-register.md')
risk_ids = set()
for c in rows(risk, r'P[RJ]-\d\d'):
    if len(c) >= 7 and c[-4].isdigit():
        risk_ids.add(c[0])
        l, i, s, lvl = int(c[-4]), int(c[-3]), int(c[-2]), c[-1]
        if l * i != s or band(s) != lvl:
            problems.append(f'risk {c[0]}: L{l} x I{i} = {l * i} ({band(l * i)}) but table says {s} ({lvl})')

# 2. PERT
est = read('estimation.md')
tot, var, owners = 0.0, 0.0, {}
for c in rows(est, r'E\d\d'):
    o, m, p, e, sd = float(c[3]), float(c[4]), float(c[5]), float(c[6]), float(c[7])
    exp_e, exp_sd = (o + 4 * m + p) / 6, (p - o) / 6
    if abs(exp_e - e) > 0.006 or abs(exp_sd - sd) > 0.006:
        problems.append(f'PERT {c[0]}: expected E={exp_e:.2f} SD={exp_sd:.2f}, table E={e} SD={sd}')
    tot += exp_e
    var += exp_sd ** 2
    owners[c[2]] = owners.get(c[2], 0) + exp_e
m_total = re.search(r'\*\*Total\*\*.*?\*\*([\d.]+)\*\*.*?\*\*([\d.]+)\*\*', est)
if not m_total or abs(float(m_total.group(1)) - tot) > 0.01 or abs(float(m_total.group(2)) - math.sqrt(var)) > 0.01:
    problems.append(f'PERT total: expected {tot:.2f} / SD {math.sqrt(var):.2f}')
for owner, hours in owners.items():
    if f'| {owner}' not in est or f'{hours:.2f}' not in est:
        problems.append(f'owner total {owner}: expected {hours:.2f}')

# 3. identifiers used vs defined
all_docs = {n: read(n) for n in os.listdir(DOCS) if n.endswith('.md')}
defined = {
    'FR': set(re.findall(r'^\| (FR-\d\d) \|', all_docs['requirements.md'], re.M)),
    'BR': set(re.findall(r'^## (BR-\d\d) ', all_docs['business-rules.md'], re.M)),
    'OBS': set(re.findall(r'^\| (OBS-\d\d) \|', all_docs['test-basis.md'], re.M)),
    'F': set(re.findall(r'^\| (F\d\d) \|', all_docs['test-basis.md'], re.M)),
    'RISK': risk_ids,
}
if len(defined['FR']) != 12 or len(defined['BR']) != 4:
    problems.append(f"expected 12 FRs and 4 BRs, found {len(defined['FR'])} and {len(defined['BR'])}")
for name, text in all_docs.items():
    if name == 'ai-use-log.md':
        continue
    for ref in set(re.findall(r'\b(FR-\d\d)\b', text)) - defined['FR']:
        problems.append(f'{name}: {ref} not defined')
    for ref in set(re.findall(r'\b(BR-\d\d)\b', text)) - defined['BR']:
        problems.append(f'{name}: {ref} not defined')
    for ref in set(re.findall(r'\b(OBS-\d\d)\b', text)) - defined['OBS']:
        problems.append(f'{name}: {ref} not defined')
    for ref in set(re.findall(r'\b(P[RJ]-\d\d)\b', text)) - defined['RISK']:
        problems.append(f'{name}: {ref} not defined')
    for ref in set(re.findall(r'\b(F\d\d)\b', text)) - defined['F']:
        problems.append(f'{name}: function {ref} not defined')
trace = all_docs['traceability.md']
for fr in sorted(defined['FR']):
    if not re.search(rf'^\| {fr} ', trace, re.M):
        problems.append(f'traceability.md: no row for {fr}')

# 4. inventory line ranges match the pinned source
inv = subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'scripts', 'source_inventory.py')], capture_output=True, text=True).stdout
source = {c[0]: c[3] for c in rows(inv, r'F\d\d')}
for c in rows(all_docs['test-basis.md'], r'F\d\d'):
    if source.get(c[0]) != c[3]:
        problems.append(f'test-basis.md {c[0]}: lines {c[3]} but source says {source.get(c[0])}')

# 5. no requirement may be FULLY VERIFIED while a mandatory test level has not run: all four test-level columns of the
# matrix header (unit, API, browser, non-functional) must say "executed and passed", and the FR's own row may not
# mention a PLANNED or PENDING test (since Phase 06 all levels have run)
header = next((l for l in trace.splitlines() if l.startswith('| FR | BR |')), '')
all_levels_run = header.count('executed and passed') == 4
if re.search(r'\| PASSED \|$', trace, re.M):
    problems.append('traceability.md uses the status PASSED (allowed: NOT TESTED, PARTIALLY TESTED, FULLY VERIFIED)')
for line in trace.splitlines():
    if not line.startswith('| FR-'):
        continue
    if not re.search(r'\| (NOT TESTED|PARTIALLY TESTED|FULLY VERIFIED) \|$', line):
        problems.append(f'traceability.md: unexpected status in {line[:20]}')
    elif line.endswith('| FULLY VERIFIED |') and (not all_levels_run or re.search(r'PLANNED|PENDING', line)):
        problems.append(f'traceability.md: {line[:20]} FULLY VERIFIED before all its mandatory test levels have run')

# 6. local Markdown links
for name, text in all_docs.items():
    for target in re.findall(r'\]\(([^)#:]+)(?:#[^)]*)?\)', text):
        if not os.path.exists(os.path.normpath(os.path.join(DOCS, target))):
            problems.append(f'{name}: broken link {target}')

print(f"checked: {len(risk_ids)} risks, {len(rows(est, r'E[0-9][0-9]'))} estimates, {len(defined['FR'])} FRs, {len(defined['BR'])} BRs, "
      f"{len(defined['OBS'])} observations, {len(defined['F'])} functions, {len(all_docs)} documents")
print('\n'.join(problems) if problems else 'ALL DOCUMENT CHECKS PASS')
sys.exit(1 if problems else 0)
