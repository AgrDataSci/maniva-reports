"""Check a rendered report before it is delivered.

Status: tested on the synthetic example, the reports later turned into templates and an internal pilot in November 2026.

Why
    The feedback of 23 November 2026 asked that an assistant verify every advertised file exists
    before it offers a link, and that checks tell descriptive screening from validated analysis.
    This script lists the files that exist, so the assistant links only those, and runs the
    mechanical part of the checklist in docs/report-standard.md. Looking at every page stays a
    human and assistant task. It also packs the report folder into one zip, so the folder reaches
    the user as a single file, the way tricot-analysis-workflows delivers an analysis project.

Usage, from the repository root
    python3 tests/check-report.py reports/<folder> [settings.yml]

Exit status 1 when a check fails. Print the "Deliver" list to the user, nothing else.
"""
import csv, glob, json, os, re, subprocess, sys, zipfile
import yaml

report = os.path.abspath(sys.argv[1])
cfg = yaml.safe_load(open(os.path.join(report, sys.argv[2] if len(sys.argv) > 2 else 'report.yml'), encoding='utf-8'))
out = os.path.join(report, 'output')
name = cfg.get('output_name') or 'report'
fails, notes = [], []
fail = fails.append

# 1. the deliverables exist and are not empty
pdf, docx = os.path.join(out, name + '.pdf'), os.path.join(out, name + '.docx')
deliver = []
for f in (pdf, docx):
    if not os.path.exists(f) or os.path.getsize(f) < 5000:
        fail(f'Missing or empty {os.path.relpath(f, report)}. Do not offer it.')
    else:
        deliver.append(f)

# 2. analysis level and status agree
pf = os.path.join(out, 'preflight.json')
level = cfg.get('analysis_level') or (json.load(open(pf)).get('analysis_level') if os.path.exists(pf) else None)
if level is None:
    fail('No analysis level. Run tests/preflight.py first, or set analysis_level in report.yml.')
elif level not in ('r-workflow', 'python-checked', 'none') and cfg.get('approved'):
    # a paper with no analysis (level none) leaves draft once its authors approve it,
    # as docs/report-standard.md says; any other level needs computed results
    fail(f'approved is true but the analysis level is {level}. Only a report computed with the R workflow, '
         'or python-checked, or a paper with no analysis that its authors approved, leaves draft.')
# a policy brief holds two pages at most
if cfg.get('type') == 'policy_brief' and os.path.exists(pdf):
    try:
        import pypdf
        n_pages = len(pypdf.PdfReader(pdf).pages)
        if n_pages > 2:
            fail(f'The policy brief has {n_pages} pages. It holds two at most. Cut text, not type size.')
    except ImportError:
        notes.append('pypdf not installed, the page count of the policy brief was not checked.')
if level == 'python-checked':
    # python-checked needs its proof. report.yml names a CSV of reference values computed in R, with an
    # ok column, and every row must pass.
    pc = cfg.get('parity_check')
    pc_path = os.path.join(report, pc) if pc else None
    if not pc_path or not os.path.exists(pc_path):
        fail('Analysis level python-checked needs parity_check in report.yml, the path of a reference check CSV.')
    else:
        rows = list(csv.DictReader(open(pc_path, encoding='utf-8')))
        bad = [r for r in rows if str(r.get('ok', '')).strip().lower() not in ('true', '1', 'yes')]
        if not rows or 'ok' not in rows[0]:
            fail(f'{pc} has no rows or no ok column.')
        elif bad:
            fail(f'{len(bad)} of {len(rows)} reference values in {pc} do not match. The level stays draft.')
        else:
            notes.append(f'Reference check {pc}, {len(rows)} of {len(rows)} values match R.')
notes.append(f'Analysis level {level}. Say it in one line when you deliver.')

# 3. every figure has its data, and every figure the text names exists
content = open(os.path.join(report, cfg.get('content') or 'content/report.md'), encoding='utf-8').read()
for fig in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', content):
    if fig.startswith('photo:'):
        continue  # a photo of the stories layout, checked in 3b
    if not os.path.exists(os.path.join(report, fig)):
        fail(f'Figure {fig} is named in the text but does not exist.')
    data = os.path.join(out, 'figure-data', os.path.basename(fig).rsplit('.', 1)[0] + '.csv')
    if not os.path.exists(data):
        fail(f'No figure data for {os.path.basename(fig)} in output/figure-data/.')
for tab in re.findall(r'<!-- insert: (\S+) -->', content):
    if not os.path.exists(os.path.join(report, tab)):
        fail(f'Table {tab} is inserted in the text but does not exist.')
if not os.path.exists(os.path.join(out, 'report-data.json')):
    fail('No output/report-data.json.')

# 3b. photos of the stories layout. Every photo the renderer used is cleared for reports in the
# CREDITS.md of tricot-workshop, the cover photo is not a small one, and every credit is printed.
photo_list = os.path.join(out, 'tables', 'photo-credits.csv')
if cfg.get('style') == 'stories' or re.search(r'\]\(photo:', content):
    import csv
    if not os.path.exists(photo_list):
        fail('The stories layout wrote no output/tables/photo-credits.csv. Render the report again.')
    else:
        used = list(csv.DictReader(open(photo_list, encoding='utf-8')))
        named = set(re.findall(r'\]\(photo:([^)\s]+)\)', content)) | set(re.findall(r'<!-- story:.*?photo=(\S+)', content))
        named |= {((cfg.get('cover_photo') or {}).get('photo'))} - {None}
        for n in sorted(named - {u['file'] for u in used}):
            fail(f'Photo {n} is named in the text or report.yml but was not rendered. Render the report again.')
        for u in used:
            if u['reports'] != 'yes':
                fail(f'Photo {u["file"]} is not cleared for reports in CREDITS.md of tricot-workshop.')
            if u['role'] == 'cover' and u['use'].startswith('small'):
                fail(f'Photo {u["file"]} is marked small and sits on the cover.')
        pdf_txt = subprocess.run(['pdftotext', pdf, '-'], capture_output=True, text=True).stdout if os.path.exists(pdf) else ''
        for credit in sorted({u['credit'] for u in used}):
            if re.sub(r'\s+', '', credit) not in re.sub(r'\s+', '', pdf_txt):
                fail(f'The credit "{credit}" is not printed in the PDF. Every photo carries its credit.')

# 3c. PRMS result candidates, after the DTA reporting guidance of December 2026 (docs/annual-report-standard.md).
# Plain titles of at most 30 words with no acronyms, descriptions of at most 300 words, public
# evidence only, and no draft among the knowledge products.
prms_csv = os.path.join(out, 'tables', 'prms-results.csv')
if os.path.exists(prms_csv):
    # an acronym is a run of two or more capitals that is not part of a code such as SYN-01 or CC0
    acronym = re.compile(r'(?<![\w-])[A-Z]{2,}s?(?![\w-])')
    private = re.compile(r'sharepoint\.com|onedrive|1drv\.ms|teams\.microsoft|^file:|^[./~]|^[A-Za-z]:\\', re.I)
    cg = ((cfg.get('reporting') or {}).get('cgspace') or {})
    for i, r in enumerate(csv.DictReader(open(prms_csv, encoding='utf-8')), 1):
        t, d = r.get('title') or '', r.get('description') or ''
        if len(t.split()) > 30:
            fail(f'PRMS candidate {i} has a title of {len(t.split())} words. PRMS takes 30 at most.')
        if acronym.findall(t):
            fail(f'PRMS candidate {i} has acronyms in its title ({", ".join(sorted(set(acronym.findall(t))))}). Spell them out.')
        if len(d.split()) > 300:
            fail(f'PRMS candidate {i} has a description of {len(d.split())} words. PRMS takes 300 at most.')
        ev = [e.strip() for e in (r.get('evidence') or '').split(';') if e.strip()]
        if not ev:
            fail(f'PRMS candidate {i} has no public evidence. Give a DOI or a CGSpace handle.')
        for e in ev:
            if private.search(e) or not re.match(r'https?://', e):
                fail(f'PRMS candidate {i} gives "{e}" as evidence. PRMS takes public links only. Local files go to source_files.')
        if r.get('type') == 'Knowledge product':
            h = (r.get('cgspace_handle') or '').strip()
            if cg.get('report') and h == cg['report'] and not cfg.get('approved'):
                fail(f'PRMS candidate {i} is this report, which is not approved. A draft is never reported.')
            if not h and not (r.get('note') or '').strip():
                fail(f'PRMS candidate {i} is a knowledge product with no CGSpace handle and no note saying it needs one.')

# 4. prose rules on the text
if '—' in content:
    fail(f'{content.count(chr(0x2014))} em-dashes in the text.')
for bad in ('Maniva', 'Tricot'):
    hits = [m.start() for m in re.finditer(r'\b' + bad + r'\b', content)]
    if hits:
        fail(f'"{bad}" capitalised {len(hits)} times. Write it in lowercase.')
if not re.search(r'(?im)^## .*limitations', content) and 'Limitations' not in (cfg.get('exclude_sections') or []):
    fail('No section on limitations in the text.')

# 5. the PDF carries the machine-readable layer
if os.path.exists(pdf):
    try:
        att = subprocess.run(['qpdf', '--list-attachments', pdf], capture_output=True, text=True).stdout
        if 'report-data.json' not in att:
            fail('The PDF has no report-data.json attached.')
    except FileNotFoundError:
        notes.append('qpdf not installed, attachments not checked.')
    txt = subprocess.run(['pdftotext', pdf, '-'], capture_output=True, text=True).stdout
    for bad in ('nan', 'NaN', '{', '}'):
        n = len(re.findall(r'(?<![\w])' + re.escape(bad) + r'(?![\w])', txt))
        if n:
            fail(f'"{bad}" appears {n} times in the PDF text. A value or a template field did not resolve.')

# 5b. every report cites maniva, in the PDF and in the Word file. The maniva reference with its DOI
# must be there in every language. The statement is a model that the agent may translate or
# reword, so its English wording only raises a note. Whitespace is ignored, because pdftotext
# breaks lines inside the citation and the DOI.
shared = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template', 'colophon.yml'), encoding='utf-8'))
squash = lambda t: re.sub(r'[\s­]+', '', t)
texts = {}
if os.path.exists(pdf):
    texts['PDF'] = subprocess.run(['pdftotext', pdf, '-'], capture_output=True, text=True).stdout
if os.path.exists(docx):
    with zipfile.ZipFile(docx) as z:
        texts['Word file'] = re.sub(r'<[^>]+>', '', z.read('word/document.xml').decode('utf-8'))
for label, t in texts.items():
    if squash(shared['maniva_doi']) not in squash(t):
        fail(f'The {label} lacks the maniva reference with its DOI. Every report cites maniva (SKILL.md, Cite maniva and maniva-reports).')
    elif squash(shared['maniva_reports_doi']) not in squash(t):
        fail(f'The {label} lacks the maniva-reports reference with its DOI. Every report generated with this repository cites it beside maniva (SKILL.md).')
    elif squash(shared['maniva_intext']) not in squash(t) and not (cfg.get('colophon') or {}).get('generated_by'):
        notes.append(f'The {label} has the maniva reference but not the English statement. Check that it says, in its own language, that the report was generated with AI through maniva and cites it.')

# 6. the report folder as one zip, written to output/ and offered with the PDF and Word file.
# The folder holds no participant-level data (AGENTS.md), so the zip carries none. Local clutter
# and earlier zips stay out.
skip_dirs = {'__pycache__', '.Rproj.user', '.git'}
skip_files = {'.DS_Store', '.Rhistory', '.RData', '.Rapp.history'}
folder = os.path.basename(report)
zpath = os.path.join(out, folder + '.zip')
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(report):
        dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
        for f in sorted(files):
            if f in skip_files or f.endswith(('.pyc', '.zip')):
                continue
            path = os.path.join(root, f)
            z.write(path, os.path.join(folder, os.path.relpath(path, report)))
deliver.append(zpath)

print('Checks failed:' if fails else 'All checks passed.')
for m in fails: print('  FAIL ', m)
for m in notes: print('  note ', m)
print('Deliver')
for f in deliver: print('  ', os.path.relpath(f))
sys.exit(1 if fails else 0)
