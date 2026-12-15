"""Render a maniva report folder to HTML and PDF, technical or annual type, in the standard or the stories layout.

Python mirror of script/03-render.R, for agents and people without R. It follows the same steps
and reads the same report.yml, theme and stylesheet. Promoted on 11 Dec 2026 from the copy of the
environment-data working paper, the newest of the per-report copies.
A change to the layout starts in the R renderer and then comes here.

Usage, from the repository root
    python3 script/render.py reports/<folder> [settings.yml]
A report folder in another repository
    MANIVA_REPORTS=<path to maniva-reports> python3 <path to maniva-reports>/script/render.py <folder>
Needs the Python packages markdown and pyyaml, and Google Chrome or Chromium.
"""
import csv
import html
import json
import os
import re
import shutil
import subprocess
import sys

import markdown
import yaml

report = os.path.abspath(sys.argv[1])
# the maniva-reports repository, which holds the themes, template and logos. A report folder inside it
# finds it by walking up. A report kept in another repository, such as the working paper of
# tricot-workshop, names the clone with the environment variable MANIVA_REPORTS.
root = os.path.abspath(os.environ['MANIVA_REPORTS']) if os.environ.get('MANIVA_REPORTS') else report
while not os.path.isdir(os.path.join(root, 'themes')):  # repository root, however deep the report folder is
    if os.path.dirname(root) == root:
        sys.exit('No maniva-reports repository above the report folder. Set MANIVA_REPORTS to the path of a clone.')
    root = os.path.dirname(root)
# an optional second argument names another settings file in the report folder, such as a
# working-paper version of the same content
cfg = yaml.safe_load(open(os.path.join(report, sys.argv[2] if len(sys.argv) > 2 else 'report.yml'), encoding='utf-8'))
theme = yaml.safe_load(open(os.path.join(root, 'themes', cfg.get('theme', 'cgiar') + '.yml'), encoding='utf-8'))
esc = html.escape
annual = cfg.get('type') == 'annual'
stories_style = cfg.get('style') == 'stories'  # magazine layout led by photographs, script/helper/stories.py
if stories_style:
    sys.path.insert(0, os.path.join(root, 'script', 'helper'))
    import stories
    photos = stories.Photos(cfg, root, report)
wp = cfg.get('type') == 'working_paper'  # working paper, after the Digital Transformation report template
# technical report of the CGIAR Accelerator on Digital Transformation, after its draft template for technical
# reports (version 1). Header and footer on every page, no cover page, two columns. Python renderer only.
tech = cfg.get('cover_style') == 'dta_technical'
# policy brief, two pages, a maniva layout that follows the CGIAR Brand Guidelines and report template
brief = cfg.get('type') == 'policy_brief'
# analysis level, from report.yml or from output/preflight.json written by tests/preflight.py
_pf = os.path.join(report, 'output', 'preflight.json')
level = cfg.get('analysis_level') or (json.load(open(_pf)).get('analysis_level') if os.path.exists(_pf) else 'draft')
_co = yaml.safe_load(open(os.path.join(root, 'template', 'colophon.yml'), encoding='utf-8'))
level_text = (_co.get('analysis_levels') or {}).get(level, '')
final_levels = ('r-workflow', 'python-checked')  # computed in R, or in Python ports checked against R values
if level == 'none':  # a paper with no analysis, such as the description of materials, a draft until the authors approve it
    if not cfg.get('approved') and not cfg.get('status'):
        cfg['status'] = _co['review_status']
elif level not in final_levels and not cfg.get('status') and not cfg.get('synthetic'):
    cfg['status'] = _co['draft_status']  # any other report is never presented as final
# authors are names, or entries with name, role and institution
people = [a if isinstance(a, dict) else {'name': a} for a in (cfg.get('authors') or [])]

# 1. content, without the sections the authors hold back --------------------
text = open(os.path.join(report, cfg.get('content') or 'content/report.md'), encoding='utf-8').read()
exclude = set(cfg.get('exclude_sections') or [])
parts = re.split(r'(?m)^(?=## )', text)
parts = [p for p in parts if not (p.startswith('## ') and p.splitlines()[0][3:].strip() in exclude)]
text = ''.join(p for p in parts if not p.startswith('# '))  # the title comes from report.yml

# 1b. tables inserted from result files, so no number is typed by hand ---------
# <!-- insert: output/tables/<file>.csv --> becomes a markdown table. The reporting fields get
# their own layout, with the value the programme gave beside the one maniva suggests.
def md_cell(v):
    if v is None or (isinstance(v, float) and v != v) or str(v).strip() in ('', 'nan', 'None'):
        return ''
    v = str(v)
    return v[:-2] if v.endswith('.0') and v[:-2].isdigit() else v.replace('|', '/')


def insert_table(m):
    path = os.path.join(report, m.group(1))
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    if os.path.basename(path) == 'reporting-fields.csv':
        out = ['| Field | Given by the programme | Suggested by maniva | Basis of the suggestion |', '|---|---|---|---|']
        group = None
        for r in rows:
            if r['group'] != group:
                group = r['group']; out.append(f'| **{group}** | | | |')
            sug = md_cell(r['suggested'])
            if r['group'] == 'Impact Areas' and sug:
                sug = {'0': '0, not targeted', '1': '1, significant', '2': '2, principal'}.get(sug, sug)
            basis = md_cell(r['rule']) + ('. ' + md_cell(r['evidence']) if md_cell(r['evidence']) else '')
            out.append(f'| {r["field"]} | {md_cell(r["given"]) or "Empty"} | {sug or "None"} | {basis} |')
        return '\n'.join(out)
    cols = list(rows[0].keys())
    return '\n'.join(['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)] +
                     ['| ' + ' | '.join(md_cell(r[c]) for c in cols) + ' |' for r in rows])

text = re.sub(r'<!-- insert: ([^ ]+) -->', insert_table, text)

# 2. markdown to HTML ---------------------------------------------------------
body = markdown.markdown(text, extensions=['tables'])

# 3. figures, an image paragraph followed by a caption paragraph --------------
widths = cfg.get('figure_widths') or {}


def figure_data(src):
    """The numbers a figure draws, from output/figure-data/, or None."""
    f = os.path.join(report, 'output', 'figure-data', os.path.basename(src).replace('.png', '.csv'))
    return (os.path.relpath(f, report), list(csv.reader(open(f, encoding='utf-8')))) if os.path.exists(f) else (None, None)


def figure(m):
    alt, src, num, cap = m.group(1), m.group(2), m.group(3), m.group(4)
    w = widths.get(os.path.basename(src), 100)
    path, rows = figure_data(src)
    hidden = ''
    if rows:
        # the table is in the text layer of the PDF, for reporting tools and screen readers, and not shown
        hidden = (f'<div class="machine-data" data-figure="{esc(num)}" data-source="{esc(path)}"><p>Data of {esc(num)}, {esc(path)}</p><table>' +
                  ''.join('<tr>' + ''.join(f'<td>{esc(c)}</td>' for c in r) + '</tr>' for r in rows) + '</table></div>')
    return (f'<figure><img src="{src}" alt="{alt}" style="width:{w}%">'
            f'<figcaption><span class="fignum">{num}</span> {cap}</figcaption>{hidden}</figure>')

body = re.sub(r'<p><img alt="([^"]*)" src="([^"]*)" ?/?></p>\s*<p><em>(Figure \d+)\. (.*?)</em></p>', figure, body, flags=re.S)

# 4. summary, a lead paragraph and finding cards ------------------------------
m = re.search(r'<h2>(?:Section \d+: )?(?:Summary|Fact sheet and executive summary)</h2>(.*?)(?=<h2>|$)', body, flags=re.S)
if m:
    s = m.group(1)
    u = re.search(r'<ul>(.*?)</ul>', s, flags=re.S)
    if u and '<strong>' in u.group(1):
        cards = re.sub(r'<li>\s*(?:<p>)?(.*?)(?:</p>)?\s*</li>', r'<div class="card">\1</div>', u.group(1), flags=re.S)
        s2 = s.replace(u.group(0), f'<div class="cards">{cards}</div>', 1)
        body = body.replace(s, s2, 1)

# 5. layout markers written in the markdown as HTML comments -------------------
# <!-- class: factsheet --> before a table gives the table that class
body = re.sub(r'<!-- class: ([\w-]+) -->\s*<table>', r'<table class="\1">', body)
# <!-- split --> before a figure and a table sets them side by side
body = re.sub(r'<!-- split -->\s*(<figure>.*?</figure>)\s*(<table.*?</table>)', r'<div class="split">\1\2</div>', body, flags=re.S)
# status chips, only where the authors wrote them
for word in ('on track', 'delayed', 'off track'):
    body = body.replace(f'[{word}]', f'<span class="chip {word.replace(" ", "-")}">{word.capitalize()}</span>')

# 6. page breaks, numbered sections and wide tables ---------------------------
for h in cfg.get('page_break_before') or []:
    body = body.replace(f'<h2>{esc(h)}</h2>', f'<h2 class="newpage">{esc(h)}</h2>')
heads = []


def section(m):
    brk, lab, nm = m.group(1), m.group(2), m.group(3)
    hid = f'sec-{len(heads) + 1}'
    heads.append((lab, nm))
    nb = ' newpage' if brk else ''
    if lab:
        return f'<h2 id="{hid}" class="section{nb}"><span class="lab">{lab}:</span> {nm}</h2>'
    return f'<h2 id="{hid}" class="unnumbered{nb}">{nm}</h2>' if annual else f'<h2 id="{hid}"{brk}>{nm}</h2>'

if wp:
    # a working paper has unnumbered sections, and its contents list the subsections too
    def wp_head(m):
        lvl, nm = m.group(1), re.sub(r'^Section \d+: ', '', m.group(3))
        hid = f'sec-{len(heads) + 1}'
        heads.append(('h' + lvl, nm))
        return f'<h{lvl} id="{hid}"{m.group(2)}>{nm}</h{lvl}>'
    body = re.sub(r'<h([23])((?: class="[^"]*")?)>(.*?)</h\1>', wp_head, body)
else:
    body = re.sub(r'<h2((?: class="newpage")?)>(?:(Section \d+): )?(.*?)</h2>', section, body)
keymsg = ''
if brief:
    # the key messages sit in a panel beside the headline number, the recommendations become numbered cards
    km = re.search(r'<h2 id="sec-\d+"[^>]*>Key messages</h2>(.*?)(?=<h2|$)', body, flags=re.S)
    if km:
        keymsg, body = km.group(1), body.replace(km.group(0), '', 1)
    body = re.sub(r'(<h2 id="sec-\d+"[^>]*>Recommendations</h2>\s*(?:<p>.*?</p>\s*)?)<ol>', r'\1<ol class="recs">', body, flags=re.S)
exsum = ''
if tech:
    # the executive summary sits beside the info column on the first page, the other sections are numbered
    # in two columns, except the closing ones
    exs = re.search(r'<h2 id="sec-\d+"[^>]*>Executive summary</h2>(.*?)(?=<h2|$)', body, flags=re.S)
    if exs:
        exsum, body = exs.group(1), body.replace(exs.group(0), '', 1)
    unnumbered = {'References', 'Acknowledgements', 'Data availability', 'Data and code availability', 'Contributors', 'Use of artificial intelligence'}
    body = re.sub(r'<h2 id="(sec-\d+)"[^>]*>(.*?)</h2>',
                  lambda m: f'<h2 id="{m.group(1)}" class="{"unnum" if m.group(2) in unnumbered else "num"}">{m.group(2)}</h2>', body)


def wide(m):
    return m.group(0).replace('<table>', '<table class="wide">', 1) if m.group(0).split('</thead>')[0].count('<th') >= 8 else m.group(0)

body = re.sub(r'<table>.*?</table>', wide, body, flags=re.S)

# 7. key result story, headline, standfirst, two columns and the side panel ---
st = re.search(r'(<h2 class="section"><span class="lab">Section \d+:</span> Key result story</h2>)(.*?)(?=<h2|$)', body, flags=re.S)
if st:
    inner = st.group(2)
    inner = re.sub(r'<h3>(.*?)</h3>', r'<h3 class="headline">\1</h3>', inner, count=1)
    inner = re.sub(r'(</h3>\s*)<p>', r'\1<p class="standfirst">', inner, count=1)
    hm = re.search(r'^(.*?<p class="standfirst">.*?</p>)(.*)$', inner, flags=re.S)
    sc = cfg.get('story') or {}
    rf_path = os.path.join(report, 'output', 'tables', 'reporting-fields.csv')
    rf = list(csv.DictReader(open(rf_path, encoding='utf-8'))) if os.path.exists(rf_path) else []
    sug_ia = [r['field'] for r in rf if r['group'] == 'Impact Areas' and r['suggested'] == '1']
    sug_sdg = next((r['suggested'] for r in rf if r['group'] == 'SDGs'), '')
    sug_rl = next((r['suggested'] for r in rf if r['field'].startswith('Innovation readiness')), '')
    # a story about one result can carry its own suggestions, when the portfolio values do not fit it
    sg = sc.get('suggested') or {}
    sug_ia = sg.get('impact_areas', sug_ia); sug_sdg = sg.get('sdgs', sug_sdg); sug_rl = sg.get('readiness_level', sug_rl)

    def item(title, v, suggestion=None):
        v = [v] if isinstance(v, str) else (v or [])
        v = [x for x in v if x]
        if v:
            val = ' &middot; '.join(esc(x) for x in v)
        elif suggestion:
            val = '<span class="empty">Suggested by maniva, to confirm</span><br>' + esc(suggestion)
        else:
            val = '<span class="empty">Empty, to be set by the programme</span>'
        return f'<div><h4>{title}</h4>{val}</div>'
    panel = ('<aside class="panel">' + item('Primary Impact Area', sc.get('primary_impact_area')) +
             item('Other Impact Areas', sc.get('other_impact_areas'), ', '.join(sug_ia) + ' (significant)' if sug_ia else None) +
             item('SDGs', sc.get('sdgs'), sug_sdg) + item('Innovation readiness', sc.get('readiness_level'), sug_rl) +
             item('Geographic scope', sc.get('geographic_scope')) +
             item('Contributing programmes and funders', sc.get('contributing')) + item('Contributing centres', sc.get('centres')) +
             item('Contributing partners', sc.get('partners')) + '</aside>')
    if hm:
        rest = hm.group(2)
        fig = re.search(r'<figure>.*?</figure>', rest, flags=re.S)
        figure_html = fig.group(0) if fig else ''
        rest = rest.replace(figure_html, '') if fig else rest
        inner = (hm.group(1) + f'<div class="storygrid"><div><div class="storytext">{rest}</div>{figure_html}</div>{panel}</div>')
    body = body.replace(st.group(0), f'<section class="story">{st.group(1)}{inner}</section>')

# 7b. stories layout, story pages, story cards, number blocks and photos in the text
story_list = []
if stories_style:
    body, story_list = stories.body(body, cfg, theme, photos)

# 8. cover from report.yml ----------------------------------------------------
def tiles_html(ts):
    return ''.join(f'<div class="tile"><div class="n">{esc(str(t["value"]))}</div><div class="l">{esc(t["label"])}</div></div>' for t in ts)

authors = [a['name'] for a in people]
author_line = ', '.join(authors[:-1]) + (' and ' if len(authors) > 1 else '') + (authors[-1] if authors else '')
inst = ' &middot; '.join(esc(i) for i in cfg.get('institutions') or [])
# logos, each a file path or an id of logos/registry.json. Each sits in a box of fixed height and
# maximum width (template/report.css), so a long wordmark does not outweigh a compact mark. The
# registry may give a mark an optical_scale, set by hand after looking at a layout.
def resolve_logos(items):
    reg = json.load(open(os.path.join(root, 'logos', 'registry.json'), encoding='utf-8'))
    insts = {i['id']: i for i in reg['institutions']}
    by_var = {v['id']: (i, v) for i in reg['institutions'] for v in i['variants']}
    rel = os.path.relpath(os.path.join(root, 'logos'), report).replace(os.sep, '/')
    out = []
    for it in items or []:
        key = (it.get('variant') or it.get('institution')) if isinstance(it, dict) else it
        if '/' in key or '.' in key:  # a file path, relative to the report folder, as before
            i, v = by_var.get(os.path.splitext(os.path.basename(key))[0], (None, None))
            out.append({'src': key, 'png': re.sub(r'[.](svg|pdf)$', '.png', key), 'name': i['name'] if i else '',
                        'scale': v['optical_scale'] if v else 1.0, 'aspect': v['aspect'] if v else None})
            continue
        if key in by_var:
            i, v = by_var[key]
        elif key in insts:
            i = insts[key]
            if not i['variants']:
                sys.exit(f'No logo file for {i["name"]} yet. See the requests in logos/README.md.')
            v = next((x for x in i['variants'] if x['status'] == 'current' and x['background'] == 'light'), i['variants'][0])
        else:
            sys.exit(f'Logo {key} is neither a file nor an id in logos/registry.json.')
        if i['status'] == 'historical':
            print(f'note: {i["name"]} now works as {insts[i["replaced_by"]]["name"]}. Its logo is kept for earlier reports.', file=sys.stderr)
        out.append({'src': f'{rel}/{v["files"][v["canonical"]]}', 'png': f'{rel}/{v["files"]["png"]}', 'name': i['name'],
                    'scale': v['optical_scale'], 'aspect': v['aspect']})
    return out

logo_list = resolve_logos(cfg.get('logos'))
def logo_img(l):
    style = f' style="--logo-scale: {l["scale"]}"' if l['scale'] != 1 else ''
    return f'<img src="{esc(l["src"])}" alt="{esc(l["name"])}"{style}>'
logos = ''.join(logo_img(l) for l in logo_list)
status = f'<div class="status">{esc(cfg["status"])}</div>' if cfg.get('status') else ''
hl = cfg.get('highlights') or []
if brief:
    stat = cfg.get('statement') or {}
    stat_html = (f'<div class="stat"><div class="n">{esc(str(stat["value"]))}</div><div class="l">{esc(stat.get("label", ""))}</div></div>'
                 if stat.get('value') else '')
    who = esc(author_line or cfg.get('corporate_author', ''))
    cover = f'''<section class="briefhead">{f'<div class="logos">{logos}</div>' if logo_list else ''}
<div class="band"><div class="kicker">{esc(cfg.get("kicker", "Policy brief"))}</div><h1>{esc(cfg["title"])}</h1>
{f'<div class="sub">{esc(cfg["subtitle"])}</div>' if cfg.get("subtitle") else ""}
<div class="meta">{" &middot; ".join(x for x in (who, esc(str(cfg.get("date", "")))) if x)}</div>{status}</div>
<div class="keyrow"><div class="keymsg"><h3>Key messages</h3>{keymsg}</div>{stat_html}</div></section>'''
elif tech:
    # authors with lettered affiliations, an info column and the executive summary, then the text
    affs = list(dict.fromkeys(a['institution'] for a in people if a.get('institution')))
    letter = {x: 'abcdefghijklmnopqrstuvwxyz'[k] for k, x in enumerate(affs)}
    names = [esc(a['name']) + (f'<sup>{letter[a["institution"]]}</sup>' if a.get('institution') else '') for a in people]
    by = ', '.join(names[:-1]) + (', and ' if len(names) > 2 else (' and ' if len(names) == 2 else '')) + (names[-1] if names else '')
    info = cfg.get('info') or {}
    def info_val(v):
        return esc(', '.join(str(x) for x in v) if isinstance(v, list) else str(v or ''))
    rows = ''.join(f'<dt>{esc(k.replace("_", " ").capitalize())}</dt><dd>{info_val(v)}</dd>' for k, v in info.items())
    cover = f'''<section class="techhead">{f'<div class="logos">{logos}</div>' if logo_list else ''}
<h1>{esc(cfg["title"])}</h1>{f'<div class="sub">{esc(cfg["subtitle"])}</div>' if cfg.get("subtitle") else ""}{status}
<div class="authors">{by or esc(cfg.get("corporate_author", ""))}</div>
<ol class="aff">{"".join(f"<li><sup>{letter[x]}</sup>{esc(x)}</li>" for x in affs)}</ol>
<div class="infosum"><aside class="info"><h3>Info</h3><dl>{rows}</dl></aside>
<div class="exsum"><h3>Executive summary</h3>{exsum}</div></div></section>'''
    body = f'<div class="cols">{body}</div>'
elif wp:
    photo = cfg.get('cover_photo')
    # cover_photo.width_mm widens a wide image, such as a world map, past the 120 mm the stylesheet allows a photograph
    width = f' style="max-width: {float(photo["width_mm"])}mm"' if photo and photo.get('width_mm') else ''
    pic = f'<img src="{esc(photo["file"])}" alt=""{width}>' if photo else ''
    # every logo of report.yml sits on the cover, side by side, such as CGIAR with the centre that led the work
    cover = f'''<section class="cover wp"><div class="head">{f'<div class="logos">{logos}</div>' if logo_list else '<span></span>'}
<div class="label">{esc(cfg.get("kicker", "Working Paper"))}</div></div>
<div class="band"><h1>{esc(cfg["title"])}</h1>{f'<div class="sub">{esc(cfg["subtitle"])}</div>' if cfg.get("subtitle") else ""}
<div class="by">{esc(author_line or cfg.get("corporate_author", ""))}</div><div class="date">{esc(str(cfg.get("date", "")))}</div>{status}</div>
<div class="field">{pic}</div></section>'''
elif cfg.get('cover_style') == 'annual':
    yr = [t for t in hl if t.get('period') == 'year']; cu = [t for t in hl if t.get('period') == 'cumulative']
    groups = (f'<div class="tilegroups"><div class="tilegroup year"><div class="gl">In {esc(str(cfg.get("reporting_year", "")))}</div>'
              f'<div class="tiles">{tiles_html(yr)}</div></div>' + (f'<div class="tilegroup cumulative"><div class="gl">Since the start, '
              f'{esc(str(cfg.get("period_label", "")))}</div><div class="tiles">{tiles_html(cu)}</div></div>' if cu else '') + '</div>')
    photo = cfg.get('cover_photo')
    pic = (f'<img src="{esc(photo["file"])}" alt=""><div class="credit">{esc(photo.get("credit", ""))}</div>' if photo
           else '<div class="rings"></div><div class="rings2"></div>')
    cover = f'''<section class="cover annual"><div class="logobar">{logos}</div>
<div class="band"><div class="programme">{esc(cfg.get("programme_label", ""))}</div><div class="kicker">{esc(cfg.get("kicker", ""))}</div>
<h1>{esc(cfg["title"])}</h1><div class="sub">{esc(cfg.get("subtitle", ""))}</div></div>
<div class="photo">{pic}</div>
<div class="bottom">{groups}<div class="inst">{inst}</div>
<div class="meta"><div>{esc(str(cfg.get("date", "")))}</div>{status}</div></div></section>'''
elif stories_style:
    cover = stories.cover(cfg, photos, logos, status)
else:
    cover = f'''<section class="cover"><div class="top"><div class="kicker">{esc(cfg.get("kicker", "Technical report"))}</div>
<h1>{esc(cfg["title"])}</h1><div class="sub">{esc(cfg.get("subtitle", ""))}</div></div>
<div class="bottom"><div class="tiles">{tiles_html(hl)}</div><div class="authors">{esc(author_line)}</div><div class="inst">{inst}</div>
{f'<div class="logos">{logos}</div>' if logos else ''}
<div class="meta"><div>{esc(str(cfg.get("date", "")))}</div>{status}</div></div></section>'''

# 9. colophon and contents, annual type only -----------------------------------
front = ''
back = ''
shared = yaml.safe_load(open(os.path.join(root, 'template', 'colophon.yml'), encoding='utf-8'))
_figd = os.path.join(report, 'output', 'figure-data')
has_figure_data = os.path.isdir(_figd) and any(f.endswith('.csv') for f in os.listdir(_figd))  # a paper with no figures makes no claim about figure data
# the statement in the language of the report, written by the agent from the model in colophon.yml
if (cfg.get('colophon') or {}).get('generated_by'):
    shared['generated_by'] = cfg['colophon']['generated_by']
if wp:
    co = cfg.get('colophon') or {}
    unit = theme.get('unit') or {}
    who = ''.join(f'<p>{esc(a["name"])}' + ''.join(f', {esc(a[k])}' for k in ('role', 'institution') if a.get(k)) + '</p>' for a in people) \
        or f'<p>{esc(cfg.get("corporate_author", ""))}</p>'
    credits = ''.join(f'<p>{esc(t)}</p>' for t in [
        ('Cover. ' + cfg['cover_photo']['credit']) if (cfg.get('cover_photo') or {}).get('credit') else '',
        ('Back cover. ' + cfg['back_figure']['credit']) if (cfg.get('back_figure') or {}).get('credit') else ''] if t)
    front = f'''<section class="inside"><h4>Authors</h4>{who}
<h4>Acknowledgements</h4><p>{esc(co.get("acknowledgements") or "")} {esc(shared["trust_fund"]) if co.get("trust_fund", True) else ""}</p>
{f'<h4>{esc(unit["name"])}</h4><p>{esc(unit["about"])}</p>' if unit else ""}
<h4>Citation</h4><p>{esc(co.get("citation", ""))}</p>
{f'<p>{esc(co["handle"])}</p>' if co.get("handle") else ""}
<h4>Use of artificial intelligence</h4><p>{esc(shared["generated_by"])} {esc(shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"])} {esc(co.get("ai_statement") or "")} {esc(level_text)}</p>
<p>Cite maniva as {esc(shared["maniva_citation"])}</p>
<p>Cite maniva-reports as {esc(shared["maniva_reports_citation"])}</p>
{f'<h4>About this document</h4><p>{esc(shared["synthetic"] if cfg.get("synthetic") else shared["example"])}</p>' if (cfg.get("example") or cfg.get("synthetic")) else ""}
{f'<h4>Machine-readable content</h4><p>{esc(shared["machine_readable"])}</p>' if has_figure_data else ""}
<p>This publication is licensed under a Creative Commons Attribution 4.0 International License ({esc(co.get("licence", "CC BY 4.0"))}).</p>
<div class="photo-credits">{credits}</div></section>'''
    items = ''.join(f'<li class="{l}"><a href="#sec-{i}"><span class="nm">{nm}</span><span class="pg">{{{{PG:sec-{i}}}}}</span></a></li>' for i, (l, nm) in enumerate(heads, 1))
    front += f'<section class="contents"><h2>Contents</h2><ol>{items}</ol></section>'
    bf = cfg.get('back_figure')
    contacts = ''.join(f'<p><strong>{esc(x["name"])}</strong>' + ''.join(f', {esc(x[k])}' for k in ('role', 'institution') if x.get(k)) +
                       (f'. <span class="link">{esc(x["email"])}</span>' if x.get('email') else '') + '</p>' for x in cfg.get('contacts') or [])
    lockup = unit.get('logo_lockup')
    back = f'''<section class="back"><div class="field">{f'<img src="{esc(bf["file"])}" alt="">' if bf else ""}</div>
<div class="band"><p>{esc(shared["cgiar_about"])}</p>{f'<h4>Contact</h4>{contacts}' if contacts else ""}</div>
<div class="foot">{f'<img src="{esc(os.path.relpath(os.path.join(root, lockup), report))}" alt="">' if lockup else ""}</div></section>'''
if brief:
    co = cfg.get('colophon') or {}
    contacts = ''.join(f'<p>{esc(x["name"])}' + ''.join(f', {esc(x[k])}' for k in ('role', 'institution') if x.get(k)) +
                       (f'. {esc(x["email"])}' if x.get('email') else '') + '</p>' for x in cfg.get('contacts') or [])
    back = f'''<section class="briefclose"><div class="grid">
<div><h4>Citation</h4><p>{esc(co.get("citation", ""))}{(" " + esc(co["handle"])) if co.get("handle") else ""}</p>
<p>This publication is licensed under a Creative Commons Attribution 4.0 International License ({esc(co.get("licence", "CC BY 4.0"))}).</p>
{f'<h4>Contact</h4>{contacts}' if contacts else ''}</div>
<div><h4>Use of artificial intelligence</h4><p>{esc(shared["generated_by"])} {esc(shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"])} {esc(co.get("ai_statement") or "")} {esc(level_text)} Cite maniva as {esc(shared["maniva_citation"])} Cite maniva-reports as {esc(shared["maniva_reports_citation"])}</p>
{f'<p><strong>About this document.</strong> {esc(shared["synthetic"] if cfg.get("synthetic") else shared["example"])}</p>' if (cfg.get("example") or cfg.get("synthetic")) else ""}
{f'<p>{esc(shared["machine_readable"])}</p>' if has_figure_data else ""}</div></div></section>'''
if tech:
    co = cfg.get('colophon') or {}
    unit = theme.get('unit') or {}
    back = f'''<section class="closing"><p>{esc(unit.get("statement", ""))}</p>
<p><strong>Citation.</strong> {esc(co.get("citation", ""))}{(" " + esc(co["handle"])) if co.get("handle") else ""}</p>
<p><strong>Use of artificial intelligence.</strong> {esc(shared["generated_by"])} {esc(shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"])} {esc(co.get("ai_statement") or "")} {esc(level_text)}
Cite maniva as {esc(shared["maniva_citation"])} Cite maniva-reports as {esc(shared["maniva_reports_citation"])}</p>
{f'<p><strong>About this document.</strong> {esc(shared["synthetic"] if cfg.get("synthetic") else shared["example"])}</p>' if (cfg.get("example") or cfg.get("synthetic")) else ""}
{f'<p><strong>Machine-readable content.</strong> {esc(shared["machine_readable"])}</p>' if has_figure_data else ""}</section>'''
if annual:
    co = cfg.get('colophon') or {}
    fund_path = os.path.join(report, 'output', 'tables', 'funders.csv')
    funders = list(csv.DictReader(open(fund_path, encoding='utf-8'))) if os.path.exists(fund_path) else []
    fund_txt = '; '.join(f'{esc(f["funder"])}, {esc(f["award"])} ({esc(f["number"])})' for f in funders)
    handle = esc(co.get('handle') or '') or '<em>Handle to be issued by CGSpace</em>'
    # texts that depend on the data module, overridable in report.yml colophon
    data_licence = co.get('data_licence', 'The trial data it uses are released under CC0 1.0.')
    evidence = co.get('evidence', 'This report presents evidence from the trial data it names.')
    ack = co.get('acknowledgements') or ('No real farmer, trial or funder is behind this synthetic report.' if cfg.get('synthetic') else
          'We thank the farmers who tested the varieties on their own farms and shared their assessments. The trials were funded by ' + fund_txt + '.')
    maps_note = '' if co.get('no_maps') else '<p>Boundaries on the maps are indicative and do not imply any opinion on the legal status of any country, territory or area, or on the delimitation of its frontiers.</p>'
    front = f'''<section class="colophon"><div class="cite">
<p><strong>Author.</strong> {esc(cfg.get("corporate_author", ""))}</p>
<p><strong>Title.</strong> {esc(co.get("title", cfg["title"]))}</p>
<p><strong>Suggested citation.</strong> {esc(co.get("citation", ""))}</p>
<p>{handle}</p>
<p>This publication is licensed under a Creative Commons Attribution 4.0 International License ({esc(co.get("licence", "CC BY 4.0"))}). {esc(data_licence)}</p></div>
<h4>Disclaimers</h4>
<p>{esc(evidence)} Views and interpretations are those of the authors and do not necessarily represent those of their institutions or funders.</p>
{maps_note}
{f'<h4>About this document</h4><p>{esc(shared["synthetic"] if cfg.get("synthetic") else shared["example"])}</p>' if (cfg.get("example") or cfg.get("synthetic")) else ""}
<h4>Use of artificial intelligence</h4><p>{esc(shared["generated_by"])} {esc(shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"])} {esc(co.get("ai_statement") or "")} {esc(level_text)}</p>
<p><strong>Cite maniva as</strong> {esc(shared["maniva_citation"])}</p>
<p><strong>Cite maniva-reports as</strong> {esc(shared["maniva_reports_citation"])}</p>
{f'<h4>Machine-readable content</h4><p>{esc(shared["machine_readable"])}</p>' if has_figure_data else ""}
<div class="ack"><h4>Acknowledgements</h4><p>{esc(ack)}</p></div></section>'''
    items = ''.join(f'<li><a href="#sec-{i}"><span class="lab">{esc(l) if l else ""}</span><span class="nm">{nm}</span><span class="pg">{{{{PG:sec-{i}}}}}</span></a></li>' for i, (l, nm) in enumerate(heads, 1))
    front += f'<section class="contents"><h2>Table of contents</h2><ol>{items}</ol></section>'

if stories_style:
    # one contents page on the theme colour, in every report type of this layout
    front = re.sub(r'<section class="contents">.*?</section>', '', front, flags=re.S) + stories.contents(heads, story_list)

# 10. theme variables and stylesheet -----------------------------------------
c, f = theme['colours'], theme['fonts']
st_cols = {f'status-{k.replace("_", "-")}': v for k, v in (theme.get('status') or {}).items()}
footer = (cfg.get('kicker', '') + '. ' + cfg['title']).replace('"', "'") if annual else cfg['title'].replace('"', "'")
if wp:
    footer = ''


def pattern_svg(w, h, n, seed, ground, mark, stroke=2.2):
    """Pattern of short curved strokes in two theme colours, drawn here, not copied from any artwork."""
    import base64, math, random
    rnd = random.Random(seed); paths = []
    for _ in range(n):
        x, y, a = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(0.6, 1.2)
        dx, dy = 7 * math.cos(a), -7 * math.sin(a)
        paths.append(f'<path d="M{x:.1f} {y:.1f} q{dx * .6 - 2:.1f} {dy * .6:.1f} {dx:.1f} {dy:.1f}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{ground}"/>'
           f'<g fill="none" stroke="{mark}" stroke-width="{stroke}" stroke-linecap="round">{"".join(paths)}</g></svg>')
    return 'url("data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode() + '")'


def strip_svg(ground, mark):
    """Thin wavy lines for the page strip."""
    import base64, math
    lines = ''.join(f'<path d="M{x} 0 ' + ' '.join(f'L{x + 2.2 * math.sin(y / 9 + x):.1f} {y}' for y in range(0, 300, 6)) + '"/>' for x in (6, 14, 22))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="30" height="300"><rect width="30" height="300" fill="{ground}"/>'
           f'<g fill="none" stroke="{mark}" stroke-width="0.7" opacity=".55">{lines}</g></svg>')
    return 'url("data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode() + '")'

extra = ''
page_css = ''
if wp and 'pattern' in c:
    # the strip down the right edge of every text page lives in the page margin boxes, the only place
    # Chrome prints outside the page area. The cover and back cover pages switch it off.
    strip = f'content: ""; background: {strip_svg(c["pattern"], c["pattern_mark"])} 0 0 / 9mm 90mm repeat-y;'
    boxes = ('right-top', 'right-middle', 'right-bottom', 'top-right-corner', 'bottom-right-corner')
    page_css = ('@page { margin: 21mm 9mm 20mm 19mm; ' + ' '.join(f'@{b} {{ {strip} }}' for b in boxes) + ' }\n' +
                '@page :first { ' + ' '.join(f'@{b} {{ content: none; background: none; }}' for b in boxes) + ' }\n' +
                '@page full { ' + ' '.join(f'@{b} {{ content: none; background: none; }}' for b in boxes) + ' }\n')
if brief:
    # no side margins on the page, so the band bleeds to the edges. The body keeps its own side padding.
    fb = 'font: 7pt var(--font-body), "Liberation Sans", sans-serif; color: var(--muted);'
    feet = (f'@bottom-left {{ content: "{esc(cfg.get("kicker", "Policy brief"))}. {cfg["title"].replace(chr(34), chr(39))}"; {fb} margin-left: 16mm; }} '
            f'@bottom-right {{ content: counter(page); {fb} margin-right: 16mm; }}')
    page_css = (f'@page {{ margin: 13mm 0 12mm 0; {feet} }}\n@page :first {{ margin: 0 0 12mm 0; {feet} }}\n')
if tech:
    unit = theme.get('unit') or {}
    def css_str(t):
        return '"' + str(t).replace('\\', '').replace('"', "'") + '"'
    first = people[0]['name'].split() if people else []
    rh = cfg.get('running_head') or (f'{first[-1]}, {first[0][0]} et al' if len(people) > 1 else (f'{first[-1]}, {first[0][0]}' if first else ''))
    box = 'font: 7.5pt var(--font-body), "Liberation Sans", sans-serif; color: var(--ink);'
    head = (f'@top-right {{ content: {css_str(cfg.get("kicker", "Technical report").upper())}; font: 400 8pt var(--font-body), "Liberation Sans", sans-serif; letter-spacing: .04em; color: var(--ink); }} '
            f'@bottom-left {{ content: {css_str(unit.get("name", "") + (" | " + unit["web"] if unit.get("web") else ""))}; {box} }} '
            f'@bottom-right {{ content: counter(page); {box} }} ')
    page_css = (f'@page {{ margin: 22mm 17mm 20mm 17mm; @top-left {{ content: {css_str(rh)}; font: italic 8pt var(--font-display), "Liberation Serif", serif; color: var(--ink); }} {head}}}\n'
                f'@page :first {{ margin: 22mm 17mm 20mm 17mm; @top-left {{ content: none; }} {head}}}\n')
if 'pattern' in c:
    extra = f' --pattern: {pattern_svg(120, 120, 34, 7, c["pattern"], c["pattern_mark"])} 0 0 / 34mm 34mm; --strip: {strip_svg(c["pattern"], c["pattern_mark"])} 0 0 / 100% 100%;'
variables = ':root {' + ''.join(f' --{k.replace("_", "-")}: {v};' for k, v in c.items()) + \
    ''.join(f' --{k}: {v};' for k, v in st_cols.items()) + \
    f' --font-body: "{f["body"]}"; --font-display: "{f["display"]}"; --font-mono: "{f["mono"]}"; --footer-title: "{footer}";{extra}' + \
    (f' --story-font: "{cfg.get("story_font", "Barlow")}";' if stories_style else '') + ' }'
if stories_style:
    # the whole document, page footers included, takes the font of the layout
    sf = cfg.get('story_font', 'Barlow')
    variables = variables.replace(f'--font-body: "{f["body"]}"', f'--font-body: "{sf}"').replace(f'--font-display: "{f["display"]}"', f'--font-display: "{sf}"')
if stories_style:
    variables = stories.font_css(root, report) + variables
css = open(os.path.join(root, 'template', 'report.css'), encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="{cfg.get("language", "en")}"><head><meta charset="utf-8">
<title>{esc(cfg["title"])}. {esc(cfg.get("subtitle", ""))}</title><style>{variables}
{css}
{page_css}</style></head><body{' class="wp"' if wp else (' class="tech"' if tech else (' class="brief"' if brief else (' class="stories"' if stories_style else '')))}>
{cover}
{front}
{body}
{back}
</body></html>'''
out_html = os.path.join(report, 'report.html')
open(out_html, 'w', encoding='utf-8').write(doc)

# 11. PDF with headless Chrome ------------------------------------------------
chrome = next((c for c in ('google-chrome', 'chromium', 'chromium-browser', 'chrome') if shutil.which(c)), None)
out_pdf = os.path.join(report, 'output', (cfg.get('output_name') or os.path.basename(report)) + '.pdf')
os.makedirs(os.path.dirname(out_pdf), exist_ok=True)
def print_pdf():
    subprocess.run([chrome, '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={out_pdf}', 'file://' + out_html], check=True, capture_output=True, timeout=300)

# Chrome has no target-counter(), so the contents get their page numbers from a first print. Each
# heading id becomes a named destination in the PDF. The numbers are written in and the page is
# printed again. A number holds two digits in the first print, so the layout does not move.
if '{{PG:' in doc:
    open(out_html, 'w', encoding='utf-8').write(re.sub(r'\{\{PG:[^}]+\}\}', '00', doc))
    print_pdf()
    import pypdf
    rd = pypdf.PdfReader(out_pdf)
    pages = {k.lstrip('/'): rd.get_destination_page_number(v) + 1 for k, v in (rd.named_destinations or {}).items()}
    doc = re.sub(r'\{\{PG:([^}]+)\}\}', lambda m: str(pages.get(m.group(1), '')), doc)
    open(out_html, 'w', encoding='utf-8').write(doc)
print_pdf()

# 11b. machine-readable summary and attachments -------------------------------
if stories_style:
    photos.write()  # output/tables/photo-credits.csv, read by tests/check-report.py and attached to the PDF
# output/report-data.json holds the reporting fields, the PRMS candidates and an index of the figure
# data. It and every aggregated result table are attached to the PDF, so a reporting tool can read
# them without parsing the layout. No participant-level table is attached.
def read_csv(p):
    return list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []

tab = os.path.join(report, 'output', 'tables'); figd = os.path.join(report, 'output', 'figure-data')
summary = dict(
    schema='maniva-reports/report-data/0.1', title=cfg['title'], subtitle=cfg.get('subtitle'), type=cfg.get('type', 'technical'),
    reporting_year=cfg.get('reporting_year'), period=cfg.get('period_label'), corporate_author=cfg.get('corporate_author'),
    authors=cfg.get('authors') or [], institutions=cfg.get('institutions') or [], status=cfg.get('status'),
    licence=(cfg.get('colophon') or {}).get('licence', 'CC BY 4.0'), handle=(cfg.get('colophon') or {}).get('handle') or None,
    data_source=cfg['data']['source'], generated_with='maniva-reports', maniva_citation=shared['maniva_citation'], maniva_reports_citation=shared['maniva_reports_citation'],
    overview=read_csv(os.path.join(tab, 'overview.csv')), reporting_fields=read_csv(os.path.join(tab, 'reporting-fields.csv')),
    prms_candidates=read_csv(os.path.join(tab, 'prms-results.csv')),
    figures=[dict(file='figures/' + f.replace('.csv', '.png'), data='figure-data/' + f) for f in sorted(os.listdir(figd))] if os.path.isdir(figd) else [])
json_path = os.path.join(report, 'output', 'report-data.json')
json.dump(summary, open(json_path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
attach = [json_path] + [os.path.join(figd, f) for f in sorted(os.listdir(figd))] if os.path.isdir(figd) else [json_path]
attach += [os.path.join(tab, f) for f in sorted(os.listdir(tab)) if f.endswith('.csv') and f != 'map-points.csv'] if os.path.isdir(tab) else []
if shutil.which('qpdf'):
    cmd = ['qpdf', out_pdf, '--replace-input']
    for a in attach:
        key = os.path.relpath(a, os.path.join(report, 'output'))
        cmd += ['--add-attachment', a, '--key=' + key, '--filename=' + key, '--mimetype=' + ('application/json' if a.endswith('.json') else 'text/csv'), '--']
    subprocess.run(cmd, check=True)
print(out_pdf)

# 12. Word version, for comments and edits ------------------------------------
# Same text as the PDF, with the styles of template/reference.docx. Figures and logos go in as
# PNG. Layout markers become plain Word content, and status chips stay as their words.
PAGE = '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'
md = text
if stories_style:
    md = stories.docx_markdown(md, photos)
split_figs = set(re.findall(r'<!-- split -->\s*!\[[^\]]*\]\(([^)]+)\)', md))
md = re.sub(r'<!--.*?-->\n?', '', md, flags=re.S)


def docx_image(m):
    alt, src, cap = m.group(1), m.group(2), m.group(3)
    w = (60 if src in split_figs else widths.get(os.path.basename(src), 100)) * 16.5 / 100
    path, rows = figure_data(src)
    if rows:
        annex.append((cap.split('.')[0], path, rows))
    return f'![]({src}){{width={w:.1f}cm}}\n\n*{cap}*'

annex = []
md = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)\s*\n\s*\n\*(Figure \d+\..*?)\*', docx_image, md, flags=re.S)
# the Word file carries the data behind the figures as a visible annex, one table per figure.
# The PDF carries the same data as hidden text and as attachments.
if annex:
    md += PAGE + '\n# Annex. Data behind the figures\n\nThe numbers each figure draws, as published with the report in `output/figure-data/`.\n'
    for num, path, rows in sorted(annex, key=lambda a: int(a[0].split()[1])):
        md += f'\n## {num}\n\nFile `{path}`.\n\n| ' + ' | '.join(rows[0]) + ' |\n|' + '---|' * len(rows[0]) + '\n' + \
              '\n'.join('| ' + ' | '.join(md_cell(c) for c in r) + ' |' for r in rows[1:]) + '\n'
if annual:
    md = re.sub(r'(?m)^## (Section \d+: )', PAGE + r'# \1', md)
    md = re.sub(r'(?m)^## ', '# ', md)
    md = re.sub(r'(?m)^### ', '## ', md)
    sc = cfg.get('story') or {}

    def val(v):
        v = [v] if isinstance(v, str) else (v or [])
        v = [x for x in v if x]
        return '; '.join(v) if v else '*To be set by the programme*'
    panel = '\n'.join(f'- **{t}.** {val(sc.get(k))}' for t, k in [
        ('Primary Impact Area', 'primary_impact_area'), ('Other Impact Areas', 'other_impact_areas'),
        ('Geographic scope', 'geographic_scope'), ('Contributing programmes and funders', 'contributing'),
        ('Contributing centres', 'centres'), ('Contributing partners', 'partners')])
    md = re.sub(r'(# Section \d+: Key result story\n.*?)(?=\n# |\Z)', lambda m: m.group(1).rstrip() + '\n\n' + panel + '\n', md, count=1, flags=re.S)

hl = cfg.get('highlights') or []
tile_rows = '\n'.join(f'| {t["label"].capitalize()} | {t["value"]} | {"In " + str(cfg.get("reporting_year")) if t.get("period") == "year" else (cfg.get("period_label") or "")} |'
                      for t in hl)
# Word, 1.4 cm high by default, and no wider than 4.9 cm, the same box as the PDF
def logo_height(l, h=1.4, w=4.9):
    h = h * l['scale']
    return round(min(h, w / l['aspect']) if l['aspect'] else h, 2)
logo_md = ' '.join(f'![]({l["png"]}){{height={logo_height(l)}cm}}' for l in logo_list)
co = cfg.get('colophon') or {}
def styled(style, txt):
    return f'::: {{custom-style="{style}"}}\n{txt}\n:::\n' if txt else ''

byline = cfg.get('corporate_author') or ', '.join(a['name'] for a in people)
if wp:
    byline = ', '.join(a['name'] for a in people) or cfg.get('corporate_author', '')
cover_md = ''
if stories_style and (cfg.get('cover_photo') or {}).get('photo'):
    _src, _credit = photos.use(cfg['cover_photo']['photo'], 'cover')
    cover_md = f'![]({_src}){{width=16.5cm}}\n\n*Photo {_credit}*\n\n'
front_md = f'''{cover_md}{logo_md}

**{cfg.get("kicker", "")}**

{styled("Title", cfg["title"])}
{styled("Subtitle", cfg.get("subtitle", ""))}
{styled("Author", byline)}
{styled("Date", str(cfg.get("date", "")))}
{"**" + cfg["status"] + "**" if cfg.get("status") else ""}

| Highlight | Value | Period |
|---|---:|---|
{tile_rows}

{" · ".join(cfg.get("institutions") or [])}
'''
if wp:
    unit = theme.get('unit') or {}
    front_md = f'''{logo_md}

**{cfg.get("kicker", "Working Paper")}**

{styled("Title", cfg["title"])}
{styled("Subtitle", cfg.get("subtitle", ""))}
{styled("Author", byline)}
{styled("Date", str(cfg.get("date", "")))}
{"**" + cfg["status"] + "**" if cfg.get("status") else ""}
''' + PAGE + '**Authors**\n\n' + '\n\n'.join(a['name'] + ''.join(', ' + a[k] for k in ('role', 'institution') if a.get(k)) for a in people) + \
        f'''

**Acknowledgements**

{co.get("acknowledgements") or ""} {shared["trust_fund"] if co.get("trust_fund", True) else ""}

{"**" + unit["name"] + "**" + chr(10) + chr(10) + unit["about"] if unit else ""}

**Citation**

{co.get("citation", "")}

**Use of artificial intelligence.** {shared["generated_by"]} {shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"]} {co.get("ai_statement") or ""} {level_text}

**Cite maniva as** {shared["maniva_citation"]}

**Cite maniva-reports as** {shared["maniva_reports_citation"]}

{"**Machine-readable content.** " + shared["machine_readable"] + " In this Word file the figure data are in the annex." if has_figure_data else ""}
'''
    md = re.sub(r'(?m)^## Section \d+: ', '## ', md)
if brief:
    stat = cfg.get('statement') or {}
    front_md = f'''{logo_md}

**{cfg.get("kicker", "Policy brief").upper()}**

{styled("Title", cfg["title"])}
{styled("Subtitle", cfg.get("subtitle", ""))}
{styled("Author", byline)}
{styled("Date", str(cfg.get("date", "")))}
{"**" + cfg["status"] + "**" if cfg.get("status") else ""}

{("**" + str(stat["value"]) + "** " + stat.get("label", "")) if stat.get("value") else ""}
'''
    contacts_md = '; '.join(x['name'] + ''.join(', ' + x[k] for k in ('role', 'institution', 'email') if x.get(k)) for x in cfg.get('contacts') or [])
    md += f'''

---

**Citation.** {co.get("citation", "")} {co.get("handle") or ""}

This publication is licensed under a Creative Commons Attribution 4.0 International License ({co.get("licence", "CC BY 4.0")}).

{("**Contact.** " + contacts_md) if contacts_md else ""}

**Use of artificial intelligence.** {shared["generated_by"]} {shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"]} {co.get("ai_statement") or ""} {level_text}

**Cite maniva as** {shared["maniva_citation"]}

**Cite maniva-reports as** {shared["maniva_reports_citation"]}

{"**Machine-readable content.** " + shared["machine_readable"] + " In this Word file the figure data are in the annex." if has_figure_data else ""}
'''
if tech:
    unit = theme.get('unit') or {}
    affs = list(dict.fromkeys(a['institution'] for a in people if a.get('institution')))
    letter = {x: 'abcdefghijklmnopqrstuvwxyz'[k] for k, x in enumerate(affs)}
    by_md = ', '.join(a['name'] + (f'^{letter[a["institution"]]}^' if a.get('institution') else '') for a in people)
    info_md = '\n'.join(f'| {k.replace("_", " ").capitalize()} | {", ".join(map(str, v)) if isinstance(v, list) else v} |' for k, v in (cfg.get('info') or {}).items())
    front_md = f'''{logo_md}

**{cfg.get("kicker", "Technical report").upper()}** {unit.get("name", "")} | {unit.get("web", "")}

{styled("Title", cfg["title"])}
{styled("Subtitle", cfg.get("subtitle", ""))}
{styled("Author", by_md)}

''' + '\n\n'.join(f'^{letter[x]}^{x}' for x in affs) + f'''

{"**" + cfg["status"] + "**" if cfg.get("status") else ""}

| Info | |
|---|---|
{info_md}
'''
    md += f'''

---

{unit.get("statement", "")}

**Citation.** {co.get("citation", "")} {co.get("handle") or ""}

**Use of artificial intelligence.** {shared["generated_by"]} {shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"]} {co.get("ai_statement") or ""} {level_text}

**Cite maniva as** {shared["maniva_citation"]}

**Cite maniva-reports as** {shared["maniva_reports_citation"]}

{"**Machine-readable content.** " + shared["machine_readable"] + " In this Word file the figure data are in the annex." if has_figure_data else ""}
'''
if annual:
    front_md += PAGE + f'''**Author.** {cfg.get("corporate_author", "")}

**Title.** {co.get("title", cfg["title"])}

**Suggested citation.** {co.get("citation", "")}

{co.get("handle") or "*Handle to be issued by CGSpace*"}

This publication is licensed under a Creative Commons Attribution 4.0 International License ({co.get("licence", "CC BY 4.0")}). {co.get("data_licence", "The trial data it uses are released under CC0 1.0.")}

{"**About this document.** " + (shared["synthetic"] if cfg.get("synthetic") else shared["example"]) + chr(10) + chr(10) if (cfg.get("example") or cfg.get("synthetic")) else ""}**Use of artificial intelligence.** {shared["generated_by"]} {shared["reviewed"] if cfg.get("approved") else shared["not_reviewed"]} {co.get("ai_statement") or ""} {level_text}

**Cite maniva as** {shared["maniva_citation"]}

**Cite maniva-reports as** {shared["maniva_reports_citation"]}

{"**Machine-readable content.** " + shared["machine_readable"] + " In this Word file the figure data are in the annex." if has_figure_data else ""}
'''
src_md = os.path.join(report, 'report-docx.md')
# numbered sections of the annual type open a new page themselves
open(src_md, 'w', encoding='utf-8').write(front_md + ('' if (annual or brief) else PAGE) + md)
out_docx = out_pdf[:-4] + '.docx'
subprocess.run(['pandoc', src_md, '-f', 'markdown', '-o', out_docx, '--reference-doc', os.path.join(root, 'template', 'reference.docx'),
                '--resource-path', report], check=True)
os.remove(src_md)
print(out_docx)
