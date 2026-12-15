"""Check that maniva-reports holds templates and no report.

Status: tested on the templates of 15 December 2026.

Why
    This repository holds the rules and the inputs to produce reports. A report lives where its
    authors keep their work and is published on CGSpace or Zenodo. A published report can come
    back here only as a template, with its data taken out and its source credited. This script
    fails when that is not true, so that no unpublished report reaches GitHub or the Zenodo
    archive of this repository.

What it checks
    1. Git tracks nothing under reports/ except reports/README.md.
    2. Every template other than blank has an acknowledgement in report.yml. A template taken
       from a report by others names that report, with a title and a CGSpace handle or a DOI.
       A template the maniva team developed sets template.origin to maniva.
    3. No template holds rendered or derived files (PDF, Word, images, JSON outputs), a script
       folder, or a CSV with data rows.
    4. Every theme in themes/ names the documents it follows in its source block.

Usage, from the repository root
    python3 tests/check-templates.py      # exit status 1 when a check fails

Needs Python 3 with pyyaml, and git for check 1.
"""
import csv, os, subprocess, sys

import yaml

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(root, 'templates')
fails = []

# 1. no report is tracked under reports/
try:
    tracked = subprocess.run(['git', 'ls-files', 'reports'], cwd=root, capture_output=True,
                             text=True, check=True).stdout.split()
    for f in tracked:
        if f != 'reports/README.md':
            fails.append(f'{f} is tracked. Reports stay out of this repository, see reports/README.md.')
except (OSError, subprocess.CalledProcessError):
    print('note: git not available, check 1 skipped')

# 2 and 3, per template
binary = ('.pdf', '.docx', '.png', '.jpg', '.jpeg', '.svg', '.json', '.zip', '.html', '.parquet')
for name in sorted(os.listdir(T)):
    folder = os.path.join(T, name)
    if not os.path.isdir(folder):
        continue
    cfg_path = os.path.join(folder, 'report.yml')
    if not os.path.exists(cfg_path):
        fails.append(f'templates/{name} has no report.yml.')
        continue
    cfg = yaml.safe_load(open(cfg_path, encoding='utf-8')) or {}
    tpl = cfg.get('template') or {}
    if name != 'blank' and tpl.get('origin') != 'maniva':
        src = tpl.get('derived_from') or {}
        if not (src.get('title') or '').strip():
            fails.append(f'templates/{name}: template.derived_from.title is empty.')
        if not ((src.get('handle') or '').strip() or (src.get('doi') or '').strip()):
            fails.append(f'templates/{name}: give the CGSpace handle or the DOI of the published '
                         f'report it comes from, in template.derived_from.')
    if name != 'blank' and not (tpl.get('acknowledgement') or '').strip():
        fails.append(f'templates/{name}: template.acknowledgement is empty.')
    for dirpath, dirnames, filenames in os.walk(folder):
        rel = os.path.relpath(dirpath, root)
        if 'script' in dirnames:
            fails.append(f'{rel}/script. Analysis code tied to one trial set stays with the report.')
        for f in filenames:
            path = os.path.join(rel, f)
            if f.lower().endswith(binary):
                fails.append(f'{path}. A template holds no rendered or derived file.')
            elif f.lower().endswith('.csv'):
                with open(os.path.join(root, path), encoding='utf-8') as fh:
                    if len(list(csv.reader(fh))) > 1:
                        fails.append(f'{path} has data rows. A template keeps the header only.')

# 4. every theme names its source documents
for name in sorted(os.listdir(os.path.join(root, 'themes'))):
    if not name.endswith('.yml'):
        continue
    theme = yaml.safe_load(open(os.path.join(root, 'themes', name), encoding='utf-8')) or {}
    docs = ((theme.get('source') or {}).get('documents')) or []
    if not docs or not all((d.get('title') or '').strip() for d in docs):
        fails.append(f'themes/{name}: name the documents the theme follows in source.documents.')

for f in fails:
    print('FAIL', f)
print(f'{len(fails)} problem(s)' if fails else 'templates and themes ok, no report tracked')
sys.exit(1 if fails else 0)
