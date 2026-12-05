"""The stories layout of maniva-reports, for the Python renderers.

Status: tested-on-synthetic-data, with reports/synthetic-example-annual/stories.yml, 2026-12-05.
script/helper/stories.R mirrors it for the R renderer and has not been executed yet.

Intent
    A magazine-style layout for annual reports and key result stories, led by photographs. It
    adds a full-bleed photo cover, a coloured contents page, an index of story cards, story pages
    with a lede column, pull quotes and photos, and blocks of key numbers. The text stays plain
    markdown with a few markers, so the same content renders in the standard layout too.

    The structure follows the magazine annual reports that research centres publish. The colours
    come from the theme and the font is Barlow, bundled in template/fonts/barlow under the SIL Open
    Font License. The layout is the team's choice and not the brand of any organisation.

Markers in content/report.md
    ## Heading                             a story, when the next line is a story marker
    <!-- story: photo=benin-26.jpg colour=2 group="Stories from the trials" -->
        The first paragraph becomes the lede, block quotes become pull quotes beside the text,
        the photo goes in the lede column with its credit. colour is a position in the palette.
    <!-- story-index -->                    a grid of cards, one per story, with its page
    <!-- numbers -->                        before a list whose items open with a bold number
    ![Description](photo:benin-02.jpg)      a photo in the text, with its credit

Photos
    Photos come from the tricot-workshop repository, assets/img/photos, and are named by file.
    CREDITS.md there gives each photo's credit, whether it is small, and whether it is cleared
    for reports (column Reports, yes or ask). Only cleared photos are used, the credit is printed
    on every photo, and a small photo never goes on the cover. The renderer copies each photo it
    uses into output/photos/ and lists it in output/tables/photo-credits.csv, which
    tests/check-report.py reads.

    The folder is found, in this order, from photos.source in report.yml, the environment variable
    MANIVA_PHOTOS, or a clone of tricot-workshop next to this repository.
"""
import csv
import html
import os
import re
import shutil
import sys

esc = html.escape
PHOTO_REPO = 'https://github.com/AgrDataSci/tricot-workshop'


# ----------------------------------------------------------------------------- photos

def photo_folder(cfg, root, report):
    """The folder that holds the photos and CREDITS.md, or exit with what to do."""
    own = (cfg.get('photos') or {}).get('source')
    tries = []
    if own:
        tries.append(own if os.path.isabs(own) else os.path.join(report, own))
    if os.environ.get('MANIVA_PHOTOS'):
        tries.append(os.environ['MANIVA_PHOTOS'])
    for up in (os.path.dirname(root), os.path.dirname(os.path.dirname(root))):
        tries.append(os.path.join(up, 'tricot-workshop', 'assets', 'img', 'photos'))
    for t in tries:
        if os.path.exists(os.path.join(t, 'CREDITS.md')):
            return os.path.abspath(t)
    sys.exit('No photo library found. Clone ' + PHOTO_REPO + ' next to maniva-reports, or set MANIVA_PHOTOS '
             'or photos.source in report.yml to its assets/img/photos folder.')


def read_credits(folder):
    """CREDITS.md as a dict, file name to description, credit, use and reports."""
    lib, cols = {}, None
    for line in open(os.path.join(folder, 'CREDITS.md'), encoding='utf-8'):
        if not line.startswith('|') or line.startswith('|---'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells[0] == 'File':
            cols = [c.lower() for c in cells]
            continue
        if cols:
            lib[cells[0]] = dict(zip(cols, cells))
    if cols is None or 'reports' not in cols:
        sys.exit('CREDITS.md of the photo library has no Reports column, so no photo is cleared for reports. '
                 'Use a version of tricot-workshop that has it.')
    return lib


class Photos:
    """Photos a report uses, with the checks of the stories layout."""

    def __init__(self, cfg, root, report):
        self.report = report
        self.folder = photo_folder(cfg, root, report)
        self.lib = read_credits(self.folder)
        self.used = []

    def use(self, name, role):
        """Copy a cleared photo into output/photos and return its path and credit."""
        p = self.lib.get(name)
        if p is None:
            sys.exit(f'Photo {name} is not in CREDITS.md of the photo library.')
        if p.get('reports') != 'yes':
            sys.exit(f'Photo {name} is not cleared for reports (Reports is "{p.get("reports")}" in CREDITS.md). Choose another, or ask {p["credit"]}.')
        if role == 'cover' and p.get('use', '').startswith('small'):
            sys.exit(f'Photo {name} is marked small in CREDITS.md and would be blurred on the cover. Choose one marked any.')
        if 'to confirm' in p['credit'].lower() or 'unknown' in p['credit'].lower():
            sys.exit(f'Photo {name} has no confirmed credit.')
        dest = os.path.join(self.report, 'output', 'photos', name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(self.folder, name), dest)
        if not any(u['file'] == name and u['role'] == role for u in self.used):
            self.used.append(dict(file=name, role=role, credit=p['credit'], description=p['description'], use=p['use'], reports=p['reports']))
        return 'output/photos/' + name, p['credit']

    def write(self):
        path = os.path.join(self.report, 'output', 'tables', 'photo-credits.csv')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['file', 'role', 'credit', 'description', 'use', 'reports'])
            w.writeheader()
            w.writerows(self.used)
        return path


def credit_line(credit):
    return f'<span class="credit">Photo {esc(credit)}</span>'


# ----------------------------------------------------------------------------- colours

def palette(theme):
    """Story colours from the theme, each with the text colour that reads on it."""
    cols = theme.get('story_colours') or \
        [theme['colours']['primary'], theme['colours'].get('accent_dark', '#494D5A')]
    def lum(h):
        v = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

    def ratio(a, b):
        hi, lo = sorted((lum(a), lum(b)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)
    # the text colour with the higher contrast ratio on the story colour, white or ink
    return [(c, max(('#FFFFFF', '#010D09'), key=lambda t: ratio(c, t))) for c in cols]


# ----------------------------------------------------------------------------- body

def attrs(s):
    """photo=a.jpg colour=2 group="Stories from the trials" to a dict."""
    return {k: (v1 or v2) for k, v1, v2 in re.findall(r'(\w+)=(?:"([^"]*)"|(\S+))', s)}


def first_sentence(text, limit=150):
    t = re.sub(r'<[^>]+>', '', text).strip()
    m = re.match(r'(.+?[.!?])(\s|$)', t)
    s = m.group(1) if m else t
    return s if len(s) <= limit else s[:limit].rsplit(' ', 1)[0] + '...'


def body(html_body, cfg, theme, photos):
    """Apply the story markers to the body HTML. Returns the body and the list of stories."""
    pal = palette(theme)
    stories = []

    # photos in the text, ![Description](photo:file.jpg), with the credit on the photo
    def inline(m):
        alt, name = m.group(1), m.group(2)
        src, credit = photos.use(name, 'text')
        return f'<figure class="photo"><img src="{esc(src)}" alt="{esc(alt)}">{credit_line(credit)}</figure>'
    html_body = re.sub(r'<p><img alt="([^"]*)" src="photo:([^"]+)" ?/?></p>', inline, html_body)

    # story sections
    # the title may not run past its own heading, or a section without a marker would swallow the next story
    pat = re.compile(r'(<h2 id="(sec-\d+)"[^>]*>((?:(?!</h2>).)*)</h2>)\s*<!-- story:(.*?)-->(.*?)(?=<h2[ >]|<!-- end-stories -->|$)', re.S)

    def story(m):
        hid, title, a, inner = m.group(2), m.group(3), attrs(m.group(4)), m.group(5)
        k = (int(a.get('colour', len(stories) + 1)) - 1) % len(pal)
        bg, fg = pal[k]
        lede = re.search(r'<p>(.*?)</p>', inner, flags=re.S)
        lede_html = lede.group(1) if lede else ''
        rest = inner.replace(lede.group(0), '', 1) if lede else inner
        quotes = re.findall(r'<blockquote>.*?</blockquote>', rest, flags=re.S)
        for q in quotes:
            rest = rest.replace(q, '', 1)
        pic, thumb = '', ''
        if a.get('photo'):
            src, credit = photos.use(a['photo'], 'story')
            pic = f'<figure class="photo">' f'<img src="{esc(src)}" alt="">{credit_line(credit)}</figure>'
            thumb = src
        stories.append(dict(id=hid, title=title, lede=first_sentence(lede_html), colour=bg, ink=fg, photo=thumb))
        group = f'<div class="group">{esc(a["group"])}</div>' if a.get('group') else ''
        quotes_html = ''.join(q.replace('<blockquote>', '<blockquote class="pull">', 1) for q in quotes)
        return (f'<section class="storypage" style="--story: {bg}; --story-ink: {fg}">{group}'
                f'<h2 id="{hid}" class="story-title">{title}</h2>'
                f'<div class="storycols"><aside><p class="lede">{lede_html}</p>{pic}{quotes_html}</aside>'
                f'<div class="storybody">{rest}</div></div></section>')
    html_body = pat.sub(story, html_body)
    html_body = html_body.replace('<!-- end-stories -->', '')

    # index of story cards, with the page of each story
    cards = ''.join(
        f'<a class="storycard" href="#{s["id"]}" style="--story: {s["colour"]}; --story-ink: {s["ink"]}">'
        + (f'<div class="pic"><img src="{esc(s["photo"])}" alt=""></div>' if s['photo'] else '<div class="pic"></div>')
        + f'<div class="txt"><h3>{s["title"]}</h3><p>{esc(s["lede"])}</p><span class="pg">Page {{{{PG:{s["id"]}}}}}</span></div></a>'
        for s in stories)
    html_body = re.sub(r'(?:<p>)?<!-- story-index -->(?:</p>)?', f'<div class="storycards">{cards}</div>', html_body)

    # blocks of key numbers, a list whose items open with a bold number
    def numbers(m):
        items = re.findall(r'<li>\s*(?:<p>)?<strong>(.*?)</strong>\s*(.*?)(?:</p>)?\s*</li>', m.group(1), flags=re.S)
        out = ''
        for i, (n, label) in enumerate(items):
            bg, fg = pal[i % len(pal)]
            out += f'<div class="numberblock" style="--story: {bg}; --story-ink: {fg}"><div class="n">{n}</div><div class="l">{label}</div></div>'
        return f'<div class="numberblocks">{out}</div>'
    html_body = re.sub(r'(?:<p>)?<!-- numbers -->(?:</p>)?\s*<ul>(.*?)</ul>', numbers, html_body, flags=re.S)
    return html_body, stories


# ----------------------------------------------------------------------------- cover and contents

def cover(cfg, photos, logos_html, status_html):
    photo = cfg.get('cover_photo') or {}
    name = photo.get('photo') or photo.get('workshop')
    if name:
        src, credit = photos.use(name, 'cover')
        pic = f'<img class="bg" src="{esc(src)}" alt="">{credit_line(credit)}'
    else:
        pic = ''
    tiles = ''.join(f'<div class="tile"><div class="n">{esc(str(t["value"]))}</div><div class="l">{esc(t["label"])}</div></div>'
                    for t in cfg.get('highlights') or [])
    logos = f'<div class="logochip">{logos_html}</div>' if logos_html else ''
    return f'''<section class="cover stories">{pic}<div class="shade"></div>{logos}
<div class="titleblock"><div class="kicker">{esc(cfg.get("kicker", ""))}</div><h1>{esc(cfg["title"])}</h1><div class="sub">{esc(cfg.get("subtitle", ""))}</div>
{f'<div class="tiles">{tiles}</div>' if tiles else ''}
<div class="meta"><span>{esc(str(cfg.get("date", "")))}</span>{status_html}</div></div></section>'''


def contents(heads, stories):
    """Full-page contents on a coloured ground. Stories carry a dot of their colour."""
    colour = {s['id']: s['colour'] for s in stories}
    items = ''
    for i, (lab, nm) in enumerate(heads, 1):
        hid = f'sec-{i}'
        dot = f'<span class="dot" style="background: {colour[hid]}"></span>' if hid in colour else '<span class="dot"></span>'
        items += f'<li><a href="#{hid}">{dot}<span class="nm">{nm}</span><span class="pg">{{{{PG:{hid}}}}}</span></a></li>'
    return f'<section class="contents stories"><h2>Contents</h2><ol>{items}</ol></section>'


def font_css(root, report, family='Barlow'):
    """@font-face rules for the bundled Barlow, with paths relative to the report folder."""
    rel = os.path.relpath(os.path.join(root, 'template', 'fonts', 'barlow'), report).replace(os.sep, '/')
    faces = [('400', 'normal', '400-normal'), ('400', 'italic', '400-italic'), ('500', 'normal', '500-normal'),
             ('600', 'normal', '600-normal'), ('700', 'normal', '700-normal'), ('800', 'normal', '800-normal')]
    return ''.join(f'@font-face {{ font-family: "{family}"; font-weight: {w}; font-style: {s}; '
                   f'src: url("{rel}/barlow-latin-{f}.woff2") format("woff2"); }}\n' for w, s, f in faces)


# ----------------------------------------------------------------------------- Word

def docx_markdown(md, photos):
    """Story markers out, photos in as files with their credit line, for the Word version."""
    def inline(m):
        src, credit = photos.use(m.group(2), 'text')
        return f'![{m.group(1)}]({src}){{width=12cm}}\n\n*Photo {credit}*'
    md = re.sub(r'!\[([^\]]*)\]\(photo:([^)]+)\)', inline, md)

    def story(m):
        a = attrs(m.group(1))
        out = f'*{a["group"]}*\n\n' if a.get('group') else ''
        if a.get('photo'):
            src, credit = photos.use(a['photo'], 'story')
            out += f'![]({src}){{width=12cm}}\n\n*Photo {credit}*\n\n'
        return out
    return re.sub(r'<!-- story:(.*?)-->\n?', story, md)
