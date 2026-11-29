"""Build the final project report (one self-contained PDF) from the project documents.

    docker build -t sqe-report:1 report
    docker run --rm -v "<repo>:/work" sqe-report:1 python report/build.py      (or: ./report/build.ps1)

Output: report/output/Project_<roll numbers>_<Section>.pdf, the brief's file-name rule, with the
cover details from report/cover.json (and report/output/report.html).

What it does:
  * Each source document (docs/*.md, report/src/*.md, a few Markdown evidence files) becomes a chapter or a numbered
    part of a chapter. Its own section numbers are kept under the chapter number (section 7 of the white-box document
    becomes 4.7); documents split across chapters are renumbered in order.
  * Figures (an image followed by an italic "*Figure x.y. ...*" caption) and tables are numbered per chapter;
    references to figures inside a document follow the new numbers; references such as `white-box-testing.md §7.4`
    become the section of this report.
  * Appendices B-F are generated from the saved artifacts of the final CI run on main (run 46267142724) and from
    tests/team/api/generated/cases.json, so every case, test, mutant and function appears in the PDF.
  * Screenshots are embedded as JPEG copies (quality 90, full resolution); diagrams as PNG.
WeasyPrint renders the HTML with CSS paged media: contents, list of figures and list of tables with page numbers,
PDF bookmarks, running headers, repeated table headers.
"""

import glob
import gzip
import html
import json
import os
import re
import shutil
import sqlite3
import tempfile
import xml.etree.ElementTree as ET

import markdown
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'report', 'output')
BUILD = os.path.join(ROOT, 'report', 'build')
IMG = os.path.join(BUILD, 'img')
CI_RUN = '46267142724'
CI = os.path.join(ROOT, 'evidence', 'phase08', f'ci-main-{CI_RUN}')
PDF_NAME = 'FAST_NUCES_SQE_Weblate_Final_Project_Report.pdf'
REPORT_DATE = '29 November 2026'
ROLLS = ('24I-3009', '24I-3181', '24I-3077')

MD_EXT = ['tables', 'fenced_code', 'attr_list', 'sane_lists']

# chapter number -> (title, parts); a part is (path, title, sections) where sections is None (whole document) or a list
# of top-level section numbers (as strings) to include, in order. A one-part chapter uses the document's numbers directly.
CHAPTERS = [
    (1, 'Project overview, scope and environment', [
        ('report/src/ch01_intro.md', 'Introduction and scope', None),
        ('docs/workflows.md', 'Workflows, roles and shared record', None),
        ('docs/business-rules.md', 'Business rules', None),
        ('docs/test-basis.md', 'Test basis', None),
        ('docs/environment.md', 'Environment, setup and reproducibility', None)]),
    (2, 'Requirements, test planning and risk', [
        ('docs/requirements.md', 'Functional and non-functional requirements', None),
        ('docs/test-plan.md', 'Test plan', None),
        ('docs/risk-register.md', 'Risk register', None),
        ('docs/estimation.md', 'Three-point estimation', None),
        ('docs/test-design.md', 'Test design: decision tables, MCC/MC/DC, state model, boundaries, access matrix', ['1', '2', '3', '4', '7']),
        ('docs/release-criteria.md', 'Release criteria and assessment gates', None),
        ('docs/traceability.md', 'Requirements traceability', None)]),
    (3, 'API testing and automated test-data generation', [
        ('report/src/ch03_api.md', 'API testing overview', None),
        ('docs/test-design.md', 'API input inventory and execution', ['5']),
        ('evidence/phase03/08_api_coverage.md', 'API coverage inventory (run 6)', None),
        ('evidence/phase03/generated_input_inventory.md', 'Generator input inventory', None)]),
    (4, 'White-box testing, static analysis and mutation analysis', [
        ('docs/white-box-testing.md', None, None)]),
    (5, 'Use cases, browser automation, usability and accessibility', [
        ('docs/use-cases.md', 'Use-case specifications', None),
        ('docs/test-design.md', 'Use cases in the test design', ['6']),
        ('docs/browser-testing.md', 'Browser testing, usability and accessibility', None)]),
    (6, 'Defensive security testing', [
        ('docs/security-testing.md', None, None)]),
    (7, 'Performance and recovery testing', [
        ('docs/performance-recovery.md', 'Performance and recovery tests', None),
        ('report/src/ch07_extra.md', 'Performance chart and recovery sequence', None)]),
    (8, 'CI quality gates, blocked and fix pull requests', [
        ('docs/ci-defects-quality-gates.md', None, ['1', '2', '3', '4', '5', '6', '7', '8', '13', '14'])]),
    (9, 'Defect management, root-cause analysis and quality metrics', [
        ('docs/ci-defects-quality-gates.md', 'Defect triage, root-cause analysis, Pareto and GQM', ['9', '10', '11', '12']),
        ('@findings', 'Findings register: root cause, severity, risk and fix', None),
        ('docs/progress-log.md', 'GQM definitions, weekly progress and triage policy', None)]),
    (10, 'Test completion report and release decision', [
        ('docs/completion-report.md', None, None)]),
]
APPENDICES = [
    ('A', 'Rubric-to-report audit', 'docs/rubric-audit.md'),
    ('B', 'Generated EP/BVA API test cases (all 77) with results', '@cases'),
    ('C', 'Test execution inventory of the final CI run', '@tests'),
    ('D', 'Function-level coverage of the inventoried functions', '@coverage'),
    ('E', 'Mutation analysis: all 275 mutants', '@mutants'),
    ('F', 'Screenshots of the automated use-case and security flows', '@gallery'),
    ('G', 'AI-use record', 'docs/ai-use-log.md'),
    ('H', 'Reproduction and evidence index', '@repro'),
]
# extra figures inserted into a document (after the line that starts with the given text)
INJECT = {
    'docs/test-design.md': [('```mermaid', '@states')],
    'docs/ci-defects-quality-gates.md': [('Design decisions:', '@ci')],
}
DIAGRAM_FIG = {
    '@states': ('report/diagrams/states.png', 'State-transition model of one translation unit: the allowed transitions T01-T14 of the table above (rendered for this report from the Mermaid source in test-design.md).'),
    '@ci': ('report/diagrams/ci.png', 'CI pipeline of `.github/workflows/ci.yml`: job order, the gates and what happens on success or failure (drawn for this report from the workflow file).'),
}

DOC_PREFIX = {}      # doc path -> prefix of its main part (for bare references)
SEC_MAP = {}         # (doc path, 'x' or 'x.y') -> report section number
CHAPTER_OF = {}      # doc path -> chapter number
GLOBAL_FIG = {}      # doc path -> {old figure number: new figure number}


# ----------------------------------------------------------------------------------------------- helpers

def rel(path):
    return os.path.relpath(path, ROOT).replace('\\', '/')


def esc(s):
    return html.escape(str(s), quote=False)


def md_inline(s):
    h = markdown.markdown(s, extensions=MD_EXT)
    return re.sub(r'^<p>|</p>$', '', h.strip())


def image(src_path):
    """Copy an image for the PDF (screenshots as high-quality JPEG) and return its file URL."""
    full = os.path.normpath(src_path)
    if not os.path.exists(full):
        raise SystemExit(f'missing image: {rel(full)}')
    name = re.sub(r'[^A-Za-z0-9._-]', '_', rel(full))
    if full.lower().endswith('.png') and '/report/' not in full.replace('\\', '/') and '/figures/' not in full.replace('\\', '/'):
        out = os.path.join(IMG, os.path.splitext(name)[0] + '.jpg')
        if not os.path.exists(out):
            Image.open(full).convert('RGB').save(out, 'JPEG', quality=90, optimize=True)
    else:
        out = os.path.join(IMG, name)
        if not os.path.exists(out):
            shutil.copyfile(full, out)
    return 'file://' + out


def split_sections(text):
    """(intro, [(num or None, heading line, body)]) for the level-2 sections of a document."""
    lines = text.split('\n')
    intro, sections, cur = [], [], None
    in_code = False
    for line in lines:
        if line.startswith('```'):
            in_code = not in_code
        if not in_code and line.startswith('## '):
            m = re.match(r'## ([0-9]+)\.?\s', line)
            cur = [m.group(1) if m else None, line, []]
            sections.append(cur)
        elif cur is None:
            intro.append(line)
        else:
            cur[2].append(line)
    return '\n'.join(intro), [(n, h, '\n'.join(b)) for n, h, b in sections]


# ----------------------------------------------------------------------------------------------- section mapping

def plan():
    """Assign report section numbers to every (document, section) before any text is converted."""
    for ch, title, parts in CHAPTERS:
        single = len(parts) == 1
        for k, (path, ptitle, secs) in enumerate(parts, 1):
            prefix = str(ch) if single else f'{ch}.{k}'
            if path.startswith('@'):
                continue
            DOC_PREFIX.setdefault(path, prefix)
            CHAPTER_OF.setdefault(path, ch)
            text = open(os.path.join(ROOT, path), encoding='utf-8').read()
            _, sections = split_sections(text)
            nums = [n for n, _, _ in sections if n]
            chosen = secs if secs else nums
            sequential = secs is not None and chosen != [str(i) for i in range(1, len(chosen) + 1)]
            for i, n in enumerate(chosen, 1):
                SEC_MAP[(path, n)] = f'{prefix}.{i if sequential else n}'
    for letter, title, path in APPENDICES:
        if not path.startswith('@'):
            DOC_PREFIX[path] = letter


def map_section(doc, ref):
    top, _, rest = ref.partition('.')
    base = SEC_MAP.get((doc, top))
    if not base:
        return None
    return base + ('.' + rest if rest else '')


DOC_RE = r'`?(?:docs/|report/src/)?([a-z][a-z0-9-]+)\.md`?'


def convert_refs(text, doc):
    names = {os.path.splitext(os.path.basename(p))[0]: p for p in DOC_PREFIX}

    def doc_section(m):
        path = names.get(m.group(1))
        if not path:
            return m.group(0)
        sec = map_section(path, m.group(2))
        if sec:
            return f'Section {sec}'
        return f'Section {DOC_PREFIX[path]}'
    text = re.sub(DOC_RE + r'(?:\s*§\s*|,?\s+section\s+)(\d+(?:\.\d+)*)', doc_section, text)

    def doc_only(m):
        path = names.get(m.group(1))
        if not path:
            return m.group(0)
        p = DOC_PREFIX[path]
        return f'Appendix {p}' if p.isalpha() else (f'Chapter {p}' if '.' not in p else f'Section {p}')
    text = re.sub(r'(?<![\w/.-])' + DOC_RE + r'(?![\w/])', doc_only, text)

    def same_doc(m):
        sec = map_section(doc, m.group(2))
        return f'{m.group(1)}{sec}' if sec else m.group(0)
    if not doc.startswith('report/src/'):   # report/src/ texts already use report section numbers
        text = re.sub(r'(§ ?|\bsection |\bSection )(\d+(?:\.\d+)*)', same_doc, text)
    return text


# ----------------------------------------------------------------------------------------------- markdown -> html

class Chapter:
    def __init__(self, key):
        self.key = str(key)
        self.fig = 0


def convert_doc(text, doc, prefix, chapter, base_level, figmap):
    """Markdown of one document part -> HTML; headings renumbered under prefix, figures numbered in chapter."""
    docdir = os.path.dirname(os.path.join(ROOT, doc))
    out, lines, i = [], text.split('\n'), 0
    for marker, key in INJECT.get(doc, []):
        for j, line in enumerate(lines):
            if line.startswith(marker):
                if marker.startswith('```'):
                    end = next(k for k in range(j + 1, len(lines)) if lines[k].startswith('```'))
                    lines[j:end + 1] = [f'@@FIG {key}']
                else:
                    lines.insert(j, f'@@FIG {key}')
                break
    # figure numbering pass: old caption number -> new number (doc-local)
    for line in lines:
        m = re.match(r'\*Figure (\d+\.\d+)\.', line)
        if m and m.group(1) not in figmap:
            pass
    blocks = []
    while i < len(lines):
        line = lines[i]
        if line.startswith('@@FIG '):
            path, cap = DIAGRAM_FIG[line[6:]]
            chapter.fig += 1
            blocks.append(('fig', image(os.path.join(ROOT, path)), cap, f'{chapter.key}.{chapter.fig}', 'diagram'))
            i += 1
            continue
        m = re.match(r'!\[([^\]]*)\]\(([^)]+)\)\s*$', line)
        if m:
            alt, src = m.group(1), m.group(2)
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            cap, old = None, None
            if j < len(lines) and re.match(r'\*Figure \d+\.\d+\.', lines[j]):
                capl = []
                while j < len(lines) and lines[j].strip():
                    capl.append(lines[j])
                    if lines[j].rstrip().endswith('*') and len(capl[-1].strip()) > 1:
                        break
                    j += 1
                captext = ' '.join(l.strip() for l in capl).strip('*').strip()
                mm = re.match(r'Figure (\d+\.\d+)\.\s*(.*)', captext, re.S)
                old, cap = mm.group(1), mm.group(2)
                i = j + 1
            else:
                cap = alt if alt and not re.match(r'Figure \d', alt) else os.path.basename(src)
                i += 1
            chapter.fig += 1
            new = f'{chapter.key}.{chapter.fig}'
            if old:
                figmap[old] = new
            kind = 'diagram' if src.endswith(('.svg',)) or '/diagrams/' in src or '/figures/' in src else 'shot'
            blocks.append(('fig', image(os.path.join(docdir, src)), cap, new, kind))
            continue
        blocks.append(('md', line))
        i += 1
    # rebuild markdown with placeholders for figures, then convert
    md_lines, figs = [], []
    for b in blocks:
        if b[0] == 'fig':
            figs.append(b)
            md_lines += ['', f'@@FIGURE{len(figs) - 1}@@', '']
        else:
            md_lines.append(b[1])
    body = '\n'.join(md_lines)

    def fig_refs(m):
        known = {**GLOBAL_FIG.get(doc, {}), **figmap}
        nums = re.sub(r'(\d+\.\d+)', lambda n: known.get(n.group(1), n.group(1)), m.group(2))
        return m.group(1) + nums
    # long identifiers in table cells (test names, paths) get invisible break opportunities after _ : / .
    body = '\n'.join(re.sub(r'[^\s|]{26,}', lambda m: re.sub(r'([_:/.,])(?=\w)', '\\1\u200b', m.group(0)), l)
                     if l.startswith('|') else l for l in body.split('\n'))
    body = cross_figs(body)
    body = re.sub(r'(?<!@)(Figures?\s+)((?:\d+\.\d+)(?:\s*(?:,|and|-|–|…|to)\s*\d+\.\d+)*)', fig_refs, body)
    body = body.replace('@Figure', 'Figure')
    GLOBAL_FIG.setdefault(doc, {}).update(figmap)
    body = convert_refs(body, doc)

    # headings: renumber and shift
    def heading(m):
        level = len(m.group(1))
        txt = m.group(2).strip()
        mm = re.match(r'(\d+(?:\.\d+)*)\.?\s+(.*)', txt)
        if mm and level >= 2:
            sec = map_section(doc, mm.group(1))
            if sec:
                txt = f'{sec} {mm.group(2)}'
        return '#' * min(6, level - 1 + base_level) + ' ' + txt
    out_lines, in_code = [], False
    for line in body.split('\n'):
        if line.startswith('```'):
            in_code = not in_code
        if not in_code and re.match(r'#{2,6} ', line):
            line = re.sub(r'^(#{2,6}) (.*)$', heading, line)
        out_lines.append(line)
    body = '\n'.join(out_lines)
    # links: keep web links, show repository paths as code, drop document links (already converted)
    body = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'@@LINK\2@@\1@@ENDLINK@@', body)
    body = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: m.group(1) if m.group(1).startswith(('Section', 'Chapter', 'Appendix', '`')) else f'{m.group(1)}', body)
    h = markdown.markdown(body, extensions=MD_EXT)
    h = re.sub(r'@@LINK(.+?)@@(.+?)@@ENDLINK@@', r'<a href="\1">\2</a>', h)
    for n, (_, src, cap, num, kind) in enumerate(figs):
        fig = (f'<figure class="{kind}" id="fig-{num}"><img src="{src}"/>'
               f'<figcaption><span class="fignum">Figure {num}.</span> {md_inline(convert_refs(cap, doc))}</figcaption></figure>')
        h = h.replace(f'<p>@@FIGURE{n}@@</p>', fig)
    return h


def cross_figs(text):
    """'other-doc.md ... Figure x.y' (same table cell or sentence): map x.y with that document's figure numbers."""
    names = {os.path.splitext(os.path.basename(p))[0]: p for p in GLOBAL_FIG}

    def repl(m):
        path = names.get(m.group(1))
        if not path:
            return m.group(0)
        nums = re.sub(r'(\d+\.\d+)', lambda n: GLOBAL_FIG[path].get(n.group(1), n.group(1)), m.group(5))
        return m.group(1) + '.md' + m.group(2) + m.group(3) + '@' + m.group(4) + nums
    return re.sub(r'([a-z][a-z0-9-]+)\.md(`?)([^|\n]*?)(Figures?\s+)((?:\d+\.\d+)(?:\s*(?:,|and|-|–|…|to)\s*\d+\.\d+)*)', repl, text)


def render_part(doc, prefix, chapter, title, secs, multi):
    text = open(os.path.join(ROOT, doc), encoding='utf-8').read()
    intro, sections = split_sections(text)
    intro = re.sub(r'^# .*\n?', '', intro.lstrip('﻿'), count=1)
    if secs:
        body = '\n'.join(h + '\n' + b for n, h, b in sections if n in secs)
        body = '\n'.join(h + '\n' + b for s in secs for n, h, b in sections if n == s)
        if secs[0] == '1' or doc.endswith('completion-report.md'):
            body = intro + '\n' + body
    else:
        body = intro + '\n' + '\n'.join(h + '\n' + b for n, h, b in sections)
    figmap = {}
    base = 3 if multi else 2
    h = convert_doc(body, doc, prefix, chapter, base, figmap)
    head = f'<h2 id="sec-{prefix}">{prefix} {esc(title)}</h2>' if multi else ''
    return head + h


# ----------------------------------------------------------------------------------------------- generated parts

def junit_cases(path):
    root = ET.parse(path).getroot()
    for tc in root.iter('testcase'):
        status = 'passed'
        for child in tc:
            if child.tag in ('failure', 'error'):
                status = 'failed'
            elif child.tag == 'skipped':
                msg = (child.get('message') or '') + (child.get('type') or '')
                status = 'xfailed (expected failure)' if 'xfail' in msg.lower() else 'skipped'
        yield tc.get('classname', ''), tc.get('name', ''), float(tc.get('time') or 0), status


def compact(v):
    if isinstance(v, dict) and set(v) == {'$repeat', 'count'}:
        return f'"{v["$repeat"]}" × {v["count"]}'
    if isinstance(v, str) and len(v) > 30 and len(set(v)) == 1:
        return f'"{v[0]}" × {len(v)}'
    if isinstance(v, list):
        return '[' + ', '.join(compact(x) for x in v) + ']'
    if isinstance(v, dict):
        return '{' + ', '.join(f'{k}: {compact(x)}' for k, x in v.items()) + '}'
    return json.dumps(v, ensure_ascii=False)


def gen_cases():
    data = json.load(open(os.path.join(ROOT, 'tests/team/api/generated/cases.json'), encoding='utf-8'))
    results = {}
    for cls, name, t, st in junit_cases(os.path.join(CI, 'integration/api/junit.xml')):
        m = re.match(r'test_generated_case\[(.*)\]$', name)
        if m:
            results[m.group(1)] = st
    rows = []
    for n, c in enumerate(data['cases'], 1):
        req = c['request']
        sent = {k: v for k, v in (req.get('body') or {}).items()}
        if req.get('query'):
            sent['query'] = req['query']
        if c['location'] == 'path':
            sent['path id'] = req['path'].get('id')
        rows.append([n, f'`{c["id"]}`', c['technique'], f'{c["location"]}: `{c["input"]}`', c['partition'], c['actor'],
                     esc(compact(sent)), esc(compact(c['expect'])), c['requirement'], results.get(c['id'], 'not in run')])
    passed = sum(1 for r in rows if r[-1] == 'passed')
    intro = (f'All {len(rows)} cases of `tests/team/api/generated/cases.json` ({data["spec_title"]}), generated from '
             f'the focused OpenAPI specification (Section 3.1). "Actual" is the result of the same case in the API job '
             f'of CI run {CI_RUN} on `main` ({passed} of {len(rows)} passed). Long strings are written as '
             f'"character × count". Inputs not shown keep their valid baseline value.')
    head = ['#', 'Case ID', 'Tech.', 'Input', 'Partition / boundary', 'Actor', 'Request (changed part)', 'Expected', 'FR', 'Actual']
    return md_table_html(intro, head, rows, cls='xwide')


def md_table_html(intro, head, rows, cls='wide'):
    out = [f'<p>{md_inline(intro)}</p>'] if intro else []
    out.append(f'<table class="{cls}"><thead><tr>' + ''.join(f'<th>{esc(h)}</th>' for h in head) + '</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>' + ''.join(f'<td>{md_inline(str(c)) if "`" in str(c) or "**" in str(c) else c}</td>' for c in r) + '</tr>')
    out.append('</tbody></table>')
    return '\n'.join(out)


def gen_tests():
    out = [f'<p>Every test case of the final CI run on <code>main</code> (run {CI_RUN}, commit <code>8e15216</code>), '
           'read from the JUnit reports saved in <code>evidence/phase08/ci-main-' + CI_RUN + '/</code>. '
           '"xfailed" marks a strict expected failure that documents an open or pinned-release defect '
           '(DC-01 in the API suite, DC-02 on the pinned release in the white-box suite).</p>']
    suites = [('White-box tests (pinned release)', 'whitebox/junit.xml'),
              ('White-box tests on the patched application', 'patched-application/junit_whitebox.xml'),
              ('API tests', 'integration/api/junit.xml'),
              ('Browser tests (Playwright)', 'integration/browser/junit.xml'),
              ('Security control tests', 'integration/security/junit_controls.xml')]
    for title, f in suites:
        rows, counts = [], {}
        for cls, name, t, st in junit_cases(os.path.join(CI, f)):
            rows.append([len(rows) + 1, f'<code>{esc(cls.split(".")[-1] or cls)}</code>', f'<code>{esc(name)}</code>', f'{t:.2f}', st])
            counts[st] = counts.get(st, 0) + 1
        summary = ', '.join(f'{v} {k}' for k, v in sorted(counts.items()))
        out.append(f'<h2 class="appsub">{esc(title)}: {len(rows)} test cases ({summary})</h2>')
        out.append(md_table_html('', ['#', 'Class / file', 'Test', 'Time (s)', 'Result'], rows, cls='tests'))
    wl = os.path.join(CI, 'patched-application/junit_weblate.xml')
    counts = {}
    for _, _, _, st in junit_cases(wl):
        counts[st] = counts.get(st, 0) + 1
    out.append(f'<p>Weblate\'s own tests of the patched code in the same run (used only as a regression check of patch '
               f'0001; not listed individually): {", ".join(f"{v} {k}" for k, v in sorted(counts.items()))}.</p>')
    return '\n'.join(out)


def gen_coverage():
    text = open(os.path.join(CI, 'whitebox/function_coverage.md'), encoding='utf-8').read()
    text = re.sub(r'^# .*\n', '', text)
    text = f'Generated in CI run {CI_RUN} by `function_coverage.py` from coverage.py\'s JSON report (branch mode). ' \
           'Body lines come from the AST of the pinned source; the gate requires 100% for the 22 in-scope functions.\n\n' + text
    return markdown.markdown(text.replace('## Totals', '**Totals**'), extensions=MD_EXT)


def gen_mutants():
    equiv = {(e['operator'], e['occurrence'], e['line'], e['column']): e['id']
             for e in json.load(open(os.path.join(ROOT, 'tests/team/mutation/equivalent_mutants.json'), encoding='utf-8'))['equivalent']}
    rows = []
    tmp = tempfile.mkdtemp()
    for f in sorted(glob.glob(os.path.join(CI, 'mutation-gate', '*.sqlite.gz'))):
        session = os.path.basename(f).split('-')[0]
        db = os.path.join(tmp, os.path.basename(f)[:-3])
        open(db, 'wb').write(gzip.decompress(open(f, 'rb').read()))
        con = sqlite3.connect(db)
        for op, occ, row, col, worker, outcome in con.execute(
                "select operator_name, occurrence, start_pos_row, start_pos_col, r.worker_outcome, r.test_outcome "
                "from mutation_specs m join work_results r on r.job_id = m.job_id where r.worker_outcome = 'NORMAL'"):
            note = f'equivalent ({equiv[(op, occ, row, col)]})' if (op, occ, row, col) in equiv else ''
            rows.append((session, row, col, op, occ, outcome.lower(), note))
        con.close()
    rows.sort(key=lambda r: (r[0] != 'validators', r[1], r[2], r[3], r[4]))
    killed = sum(1 for r in rows if r[5] == 'killed')
    table = [[n, r[0], r[1], r[2], f'`{r[3]}`', r[4], r[5], r[6]] for n, r in enumerate(rows, 1)]
    intro = (f'All {len(rows)} mutants executed in CI run {CI_RUN} (12 shards, merged by the mutation gate): '
             f'{killed} killed, {len(rows) - killed} survived, all survivors being the 4 reviewed equivalent mutants '
             f'(Section 4.7.4). Modules: `validators` = `weblate/trans/validators.py`, `permissions` = '
             f'`weblate/auth/permissions.py`; line and column are in the pinned source; `sqe/...` operators are the '
             f'custom operators CMO-1 and CMO-2.')
    return md_table_html(intro, ['#', 'Module', 'Line', 'Col', 'Operator', 'Occ.', 'Outcome', 'Note'], table, cls='tests')


def gen_gallery(chapter):
    shots = []
    for d in sorted(glob.glob(os.path.join(ROOT, 'evidence/phase05/screenshots/uc0*/*'))):
        files = sorted(glob.glob(os.path.join(d, '*.png')))
        if files:
            uc, flow = d.replace('\\', '/').split('/')[-2:]
            fid, _, rest = flow.partition('-')
            flow_id = 'M' if fid == 'main' else fid.upper()
            shots.append((files[-1], f'{uc.upper()}-{flow_id}: {rest.replace("-", " ")}'))
    for d in sorted(glob.glob(os.path.join(ROOT, 'evidence/phase06/browser/screenshots/*/*'))):
        files = sorted(glob.glob(os.path.join(d, '*.png')))
        if files:
            w = d.replace('\\', '/').split('/')[-1].split('-')
            shots.append((files[-1], '-'.join(w[:3]).upper() + ': ' + ' '.join(w[3:])))
    out = ['<p>The last screenshot of every automated use-case flow (Phase 05, final desktop run) and of the FR-12 and '
           'security flows (Phase 06), each a full 1920×1080 capture of the browser window taken by the test itself after '
           'its postcondition check. The flow results are in Section 5.3.4 and Chapter 6.</p>']
    for src, cap in shots:
        chapter.fig += 1
        num = f'{chapter.key}.{chapter.fig}'
        out.append(f'<figure class="shot half" id="fig-{num}"><img src="{image(src)}"/><figcaption><span class="fignum">'
                   f'Figure {num}.</span> {esc(cap)} (<code>{esc(rel(src))}</code>)</figcaption></figure>')
    return '\n'.join(out)


def gen_findings():
    d = json.load(open(os.path.join(ROOT, 'evidence/phase07/defects.json'), encoding='utf-8'))
    rows = []
    for t in d['triage']:
        rows.append([f'**{t["id"]}**', esc(t['title']), t['classification'], f'{t["severity"]} / {t["priority"]}',
                     esc(f'{t["requirement"]}; {t["risk"]}'), esc(t['root_cause']), esc(t['fix'])])
    intro = ('Every finding of the API, white-box, browser, accessibility, security and performance testing, with its '
             'root cause, severity, risk and fix or disposition, as the brief requires (from `evidence/phase07/defects.json`). '
             'The accessibility findings with element, impact and fix are in Section 5.3.6, and the ZAP alert triage in '
             'Section 6.4; their dispositions are summarised here by OBS-17 to OBS-20.')
    return md_table_html(intro, ['ID', 'Finding', 'Classification', 'Sev. / prio.', 'Requirement; risk', 'Root cause', 'Fix / disposition'], rows, cls='xwide')


def gen_repro():
    readme = open(os.path.join(ROOT, 'README.md'), encoding='utf-8').read()
    m = re.search(r'## Setup and daily use.*?(?=\n## )', readme, re.S)
    text = (m.group(0).replace('## Setup and daily use (PowerShell, repository root)', '**Setup and daily use** (PowerShell, repository root)')
            if m else '')
    ev = ['| Folder | Content |', '|---|---|']
    for p in sorted(glob.glob(os.path.join(ROOT, 'evidence', 'phase*'))):
        readme_p = os.path.join(p, 'README.md')
        first = ''
        if os.path.exists(readme_p):
            first = open(readme_p, encoding='utf-8').readline().lstrip('# ').strip()
        ev.append(f'| `{rel(p)}/` | {first} |')
    body = ('The repository https://github.com/Swagger627/SQE-Project- is supporting evidence: it holds the pinned '
            'source, every script and test, the CI configuration, and the original outputs of every run. Nothing in it '
            'is needed to read this report.\n\n' + text + '\n\n**Evidence folders**\n\n' + '\n'.join(ev))
    return markdown.markdown(convert_refs(body, 'README.md'), extensions=MD_EXT)


# ----------------------------------------------------------------------------------------------- assembly

def number_tables(body):
    """Add 'Table C.n' captions (the nearest heading as title) and width classes to every table."""
    out, pos, chapter, last_heading, counts = [], 0, '0', '', {}
    for m in re.finditer(r'<h([1-4])([^>]*)>(.*?)</h\1>|<table( class="[^"]*")?>', body, re.S):
        out.append(body[pos:m.start()])
        pos = m.end()
        if m.group(1):
            if m.group(1) == '1':
                cm = re.search(r'data-chapter="([^"]+)"', m.group(2))
                chapter = cm.group(1) if cm else chapter
            last_heading = re.sub(r'<[^>]+>', '', m.group(3))
            last_heading = re.sub(r'^(Appendix [A-I] |[0-9.]+ )', '', last_heading).strip()
            out.append(m.group(0))
            continue
        if chapter == '0':
            out.append(m.group(0))
            continue
        counts[chapter] = counts.get(chapter, 0) + 1
        num = f'{chapter}.{counts[chapter]}'
        cls = m.group(4) or ''
        if not cls:
            first_row = body[pos:body.find('</tr>', pos)]
            ncol = first_row.count('<th')
            cls = ' class="xwide"' if ncol >= 9 else (' class="wide"' if ncol >= 6 else '')
        out.append(f'<table{cls} id="tab-{num}"><caption><span class="tabnum">Table {num}.</span> {last_heading}</caption>')
    out.append(body[pos:])
    return ''.join(out)


def add_ids(body):
    n = [0]

    def h(m):
        if 'id="' in m.group(2):
            return m.group(0)
        n[0] += 1
        return f'<h{m.group(1)}{m.group(2)} id="h{n[0]}">'
    return re.sub(r'<h([1-4])([^>]*)>', h, body)


def toc(body):
    items = []
    for m in re.finditer(r'<h([1-3])[^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', body, re.S):
        level, hid, text = int(m.group(1)), m.group(2), re.sub(r'<[^>]+>', '', m.group(3))
        if 'notoc' in m.group(0):
            continue
        items.append(f'<li class="toc{level}"><a href="#{hid}">{text}</a></li>')
    figs = [f'<li><a href="#{m.group(1)}">Figure {m.group(2)}. {short(m.group(3))}</a></li>'
            for m in re.finditer(r'<figure[^>]*id="(fig-[^"]+)"><img[^>]*/><figcaption><span class="fignum">Figure ([^<]+)\.</span>(.*?)</figcaption>', body, re.S)]
    tabs = [f'<li><a href="#{m.group(1)}">Table {m.group(2)}. {short(m.group(3))}</a></li>'
            for m in re.finditer(r'<table[^>]*id="(tab-[^"]+)"><caption><span class="tabnum">Table ([^<]+)\.</span>(.*?)</caption>', body, re.S)]
    return items, figs, tabs


def short(cap):
    t = re.sub(r'<[^>]+>', '', cap).strip()
    t = html.unescape(t)
    s = re.split(r'(?<=[.:;])\s', t, maxsplit=1)[0].rstrip('.:;')
    return esc(s if len(s) <= 110 else s[:107].rsplit(' ', 1)[0] + ' …')


def cover_details():
    c = json.load(open(os.path.join(ROOT, 'report/cover.json'), encoding='utf-8'))
    for key in ('department', 'section', 'instructor'):
        if c.get(key) is not None and not str(c[key]).strip():
            raise SystemExit(f'report/cover.json: {key} is empty; use null until it is known')
    if c.get('section') and not re.fullmatch(r'[A-Za-z0-9-]{1,6}', str(c['section'])):
        raise SystemExit('report/cover.json: section must be a short code such as A')
    return c


def pdf_name(c):
    """The brief's rule: Project_RollNumber1_RollNumber2_RollNumber3_Section.pdf (draft name until the section is known)."""
    return f"Project_{'_'.join(ROLLS)}_{c['section']}.pdf" if c.get('section') else PDF_NAME


STUDENTS = (('Faseeh', '24I-3009', 'Swagger627'), ('Mughees Hiader', '24I-3181', 'MugheesHiader476'), ('Mazhar', '24I-3077', 'mazhar3077'))


def cover(c):
    def value(key, placeholder):
        return esc(c[key]) if c.get(key) else f'<span class="ph">{placeholder}</span>'
    logo = os.path.join(ROOT, 'report/assets/fast-nuces-logo.png')
    students = ''.join(f'<div class="student"><b>{esc(n)}</b>, {esc(r)}, GitHub: {esc(g)}</div>' for n, r, g in STUDENTS)
    return f'''<section class="cover">
<img class="logo" src="{image(logo)}" alt="FAST-NUCES logo"/>
<div class="uni">National University of Computer and Emerging Sciences (FAST-NUCES)</div>
<div class="dept">{value('department', '[department to be confirmed by the team]')}</div>
<div class="course">SE3002 Software Quality Engineering<br/>Fall 2026, Section {value('section', '[to be confirmed]')}</div>
<div class="title">Software Quality Engineering and Automated Testing of Weblate</div>
<div class="subtitle">Translation and Review Module: Final Project Report</div>
<div class="students"><div class="label">Submitted by</div>{students}</div>
<div class="meta">Submitted to: {value('instructor', '[instructor to be confirmed by the team]')}<br/>
Submission date: {REPORT_DATE}<br/>
Repository: https://github.com/Swagger627/SQE-Project- (branch main)<br/>
System under test: Weblate 2026.11.2, commit 3562388dd005298e3d2c06562987dd3e07be1c89</div>
</section>'''


def main():
    shutil.rmtree(BUILD, ignore_errors=True)
    os.makedirs(IMG)
    os.makedirs(OUT, exist_ok=True)
    details = cover_details()
    plan()
    parts = []
    front = open(os.path.join(ROOT, 'report/src/front.md'), encoding='utf-8').read()
    for sec in re.split(r'^(?=# )', front, flags=re.M):
        if not sec.strip():
            continue
        title = sec.split('\n', 1)[0][2:]
        h = markdown.markdown(convert_refs(sec.split('\n', 1)[1], 'front'), extensions=MD_EXT)
        parts.append(f'<section class="front"><h1 data-chapter="0" class="front">{esc(title)}</h1>{h}</section>')
        if title == 'How to read this report':
            parts.append('@@TOC@@')
    for ch, title, cparts in CHAPTERS:
        chapter = Chapter(ch)
        html_parts = [f'<section class="chapter"><h1 data-chapter="{ch}">Chapter {ch} {esc(title)}</h1>']
        multi = len(cparts) > 1
        for k, (path, ptitle, secs) in enumerate(cparts, 1):
            prefix = f'{ch}.{k}' if multi else str(ch)
            if path == '@findings':
                html_parts.append(f'<h2 id="sec-{prefix}">{prefix} {esc(ptitle)}</h2>' + gen_findings())
            else:
                html_parts.append(render_part(path, prefix, chapter, ptitle or title, secs, multi))
        html_parts.append('</section>')
        parts.append('\n'.join(html_parts))
    refs = open(os.path.join(ROOT, 'report/src/references.md'), encoding='utf-8').read()
    refs_h = markdown.markdown(re.sub(r'^# .*\n', '', refs).replace('\n## ', '\n### '), extensions=MD_EXT)
    parts.append(f'<section class="chapter"><h1 data-chapter="R">References</h1>{refs_h}</section>')
    gens = {'@cases': gen_cases, '@tests': gen_tests, '@coverage': gen_coverage, '@mutants': gen_mutants, '@repro': gen_repro}
    for letter, title, path in APPENDICES:
        chapter = Chapter(letter)
        if path == '@gallery':
            inner = gen_gallery(chapter)
        elif path.startswith('@'):
            inner = gens[path]()
        else:
            text = open(os.path.join(ROOT, path), encoding='utf-8').read()
            text = re.sub(r'^# .*\n', '', text, count=1)
            inner = convert_doc(text, path, letter, chapter, 2, {})
        parts.append(f'<section class="chapter appendix"><h1 data-chapter="{letter}">Appendix {letter} {esc(title)}</h1>{inner}</section>')
    body = '\n'.join(parts)
    body = number_tables(body)
    body = add_ids(body)
    items, figs, tabs = toc(body)
    toc_html = (f'<section class="front toc"><h1 class="front notoc" id="contents">Contents</h1><ul>{"".join(items)}</ul></section>'
                f'<section class="front toc"><h1 class="front notoc" id="lof">List of figures</h1><ul class="lof">{"".join(figs)}</ul></section>'
                f'<section class="front toc"><h1 class="front notoc" id="lot">List of tables</h1><ul class="lof">{"".join(tabs)}</ul></section>')
    body = body.replace('@@TOC@@', toc_html)
    css = open(os.path.join(ROOT, 'report/style.css'), encoding='utf-8').read()
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Software Quality Engineering and Automated '
           f'Testing of Weblate: Final Project Report</title><meta name="author" content="Faseeh, Mughees Hiader, Mazhar">'
           f'<style>{css}</style></head><body>{cover(details)}{body}</body></html>')
    out_html = os.path.join(OUT, 'report.html')
    open(out_html, 'w', encoding='utf-8').write(doc)
    from weasyprint import HTML
    name = pdf_name(details)
    for old in glob.glob(os.path.join(OUT, '*.pdf')):   # exactly one submission PDF in report/output/
        if os.path.basename(old) != name:
            os.remove(old)
    HTML(filename=out_html, base_url=ROOT).write_pdf(os.path.join(OUT, name))
    stats = {'figures': len(figs), 'tables': len(tabs), 'headings': len(items),
             'screenshots': len([f for f in os.listdir(IMG) if f.endswith('.jpg')]),
             'images': len(os.listdir(IMG))}
    existing = set(re.findall(r'id="fig-([^"]+)"', body))
    text_only = re.sub(r'<[^>]+>', ' ', body)
    dangling = sorted({n for n in re.findall(r'(?<![0-9.] )Figures?\s+([A-Z0-9]+\.\d+)(?!\s+[A-Z][a-z])', text_only) if n not in existing})
    stats['dangling_figure_refs'] = dangling
    stats['pdf'] = name
    # any marked placeholder left anywhere in the document (cover fields, or bracketed "to be confirmed" text)
    stats['placeholders'] = len(re.findall(r'\[[^\]]*to be confirmed[^\]]*\]', re.sub(r'<[^>]+>', ' ', doc)))
    json.dump(stats, open(os.path.join(OUT, 'build_stats.json'), 'w'), indent=1)
    print(json.dumps(stats))


if __name__ == '__main__':
    main()
