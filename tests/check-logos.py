"""Check the logo library against its registry.

Status: tested on the logo library of 5 December 2026.

Why
    logos/registry.json tells people and AI agents which logo files exist, what each one is and
    where it comes from. This script keeps that true. It fails when the registry and the files
    disagree, for example a variant labelled vector whose SVG wraps an image, a file nobody
    listed, or an SVG that could run code. It does not fail because an organisation has not sent
    a vector file yet. Those stay listed as requests in logos/README.md.

Usage, from the repository root
    python3 tests/check-logos.py                 # checks, exit status 1 when one fails
    python3 tests/check-logos.py --sheet out.png # also draws a contact sheet for checking by eye

Needs Python 3 with Pillow. jsonschema and pdfimages (poppler) are used when present,
and their checks are skipped with a note when not.
"""
import json, os, re, shutil, subprocess, sys

from PIL import Image

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(root, 'logos')
reg = json.load(open(os.path.join(L, 'registry.json'), encoding='utf-8'))
fails, notes = [], []
fail = fails.append

# 1. the registry follows its schema
try:
    import jsonschema
    schema = json.load(open(os.path.join(L, 'registry.schema.json'), encoding='utf-8'))
    for e in jsonschema.Draft202012Validator(schema).iter_errors(reg):
        fail(f'Schema, {"/".join(str(p) for p in e.path)}: {e.message}')
except ImportError:
    notes.append('jsonschema not installed, schema not checked.')

# 2. identifiers are unique and links resolve
inst_ids = [i['id'] for i in reg['institutions']]
var_ids = [v['id'] for i in reg['institutions'] for v in i['variants']]
for ids, what in ((inst_ids, 'institution'), (var_ids, 'variant')):
    for d in sorted({x for x in ids if ids.count(x) > 1}):
        fail(f'Duplicate {what} id {d}.')
for i in reg['institutions']:
    if i['status'] == 'historical' and i['replaced_by'] not in inst_ids:
        fail(f'{i["id"]} is historical but replaced_by does not name an institution.')
    if i['status'] == 'current' and i['replaced_by']:
        fail(f'{i["id"]} is current but has replaced_by.')
    if i['status'] == 'current' and i['variants'] and not any(v['status'] == 'current' for v in i['variants']):
        fail(f'{i["id"]} is current but has no current variant.')
    if i.get('brand_guide') and not os.path.isfile(os.path.join(L, i['brand_guide'])):
        fail(f'{i["id"]} names the brand guide {i["brand_guide"]}, which is not in logos/.')

# 3. every file is listed, and every listed file exists
listed = {f for i in reg['institutions'] for v in i['variants'] for f in v['files'].values()}
on_disk = {f for f in os.listdir(L) if f.endswith(('.svg', '.pdf', '.png')) and f != 'maniva-logo.svg'}
for f in sorted(on_disk - listed):
    fail(f'{f} is in logos/ but not in the registry.')
for f in sorted(listed - on_disk):
    fail(f'{f} is in the registry but not in logos/.')

# 4. each variant is what the registry says it is
has_pdfimages = shutil.which('pdfimages') is not None
if not has_pdfimages:
    notes.append('pdfimages not installed, PDF images not checked.')
unsafe = re.compile(r'<script|<foreignObject|\son[a-z]+\s*=|<!ENTITY|(?:xlink:)?href\s*=\s*["\'](?:https?:|file:|//)', re.I)
for i in reg['institutions']:
    for v in i['variants']:
        vid, files, vt = v['id'], v['files'], v['vector_type']
        for f in files.values():
            if os.path.splitext(f)[0] != vid:
                fail(f'{f} does not carry the variant id {vid} as its name.')
        if v['canonical'] not in files:
            fail(f'{vid} names {v["canonical"]} as canonical but has no such file.')
        if vt in ('vector', 'extracted', 'traced', 'raster-in-svg') and 'svg' not in files:
            fail(f'{vid} is {vt} but has no SVG.')
        if vt == 'raster' and ('svg' in files or 'pdf' in files):
            fail(f'{vid} is raster but has an SVG or PDF. Classify it by what the file holds.')
        png = Image.open(os.path.join(L, files['png']))
        aspect = png.width / png.height
        if abs(aspect - v['aspect']) > 0.02 * v['aspect']:
            fail(f'{vid} aspect is {aspect:.2f} in the PNG, {v["aspect"]} in the registry.')
        if png.height != v['png_height']:
            fail(f'{vid} PNG is {png.height} pixels high, {v["png_height"]} in the registry.')
        transparent = png.mode in ('RGBA', 'LA') and png.getchannel('A').getextrema()[0] < 255
        if transparent != v['png_transparent']:
            fail(f'{vid} PNG transparency is {transparent}, {v["png_transparent"]} in the registry.')
        if png.height < 400:
            notes.append(f'{vid} PNG is {png.height} pixels high. Keep it small on the page.')
        if 'svg' in files:
            t = open(os.path.join(L, files['svg']), encoding='utf-8', errors='replace').read()
            if not t.lstrip().startswith(('<?xml', '<svg', '<!--')) or '<svg' not in t:
                fail(f'{files["svg"]} does not look like an SVG.')
            m = unsafe.search(t)
            if m:
                fail(f'{files["svg"]} holds {m.group(0)!r}. Logos must not carry scripts, events or external links.')
            images = len(re.findall(r'<image\b', t))
            if vt == 'raster-in-svg' and images == 0:
                fail(f'{vid} is labelled raster-in-svg but its SVG holds no image.')
            if vt != 'raster-in-svg' and images:
                fail(f'{vid} is labelled {vt} but its SVG wraps {images} image(s). Label it raster-in-svg.')
            vb = re.search(r'viewBox\s*=\s*"\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', t)
            if not vb:
                fail(f'{files["svg"]} has no viewBox.')
            elif abs(float(vb.group(1)) / float(vb.group(2)) - aspect) > 0.05 * aspect:
                fail(f'{vid} SVG and PNG differ in shape ({float(vb.group(1)) / float(vb.group(2)):.2f} against {aspect:.2f}).')
        if 'pdf' in files and has_pdfimages:
            out = subprocess.run(['pdfimages', '-list', os.path.join(L, files['pdf'])], capture_output=True, text=True).stdout
            n = len(out.splitlines()[2:])
            if vt != 'raster-in-svg' and n:
                fail(f'{vid} is labelled {vt} but its PDF holds {n} image(s).')

# 5. the README names every variant and every institution without a file
readme = open(os.path.join(L, 'README.md'), encoding='utf-8').read()
for vid in var_ids:
    if f'`{vid}' not in readme:
        fail(f'logos/README.md does not name the variant {vid}.')
for i in reg['institutions']:
    if not i['variants'] and i['name'] not in readme:
        fail(f'logos/README.md does not list {i["name"]}, which has no logo file yet, among the requests.')

# 6. contact sheet, every variant at cover size on its background
if '--sheet' in sys.argv:
    from PIL import ImageDraw
    out = sys.argv[sys.argv.index('--sheet') + 1]
    rows = [(i, v) for i in reg['institutions'] for v in i['variants']]
    H, W = 90, 1000
    sheet = Image.new('RGB', (W, len(rows) * (H + 14)), 'white')
    d = ImageDraw.Draw(sheet)
    for k, (i, v) in enumerate(rows):
        y = k * (H + 14)
        d.rectangle([300, y, W, y + H + 6], fill=(20, 70, 50) if v['background'] == 'dark' else (255, 255, 255), outline=(220, 220, 220))
        d.text((6, y + 10), v['id'], fill='black')
        d.text((6, y + 28), f'{v["vector_type"]}, {"/".join(v["files"])}', fill=(90, 90, 90))
        d.text((6, y + 46), f'{v["status"]}, PNG {v["png_height"]} px' + (f', {i["status"]} institution' if i['status'] != 'current' else ''), fill=(90, 90, 90))
        im = Image.open(os.path.join(L, v['files']['png'])).convert('RGBA')
        w = min(int(H * im.width / im.height), W - 320)
        im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        sheet.paste(im, (310, y + 3 + (H - im.height) // 2), im)
    sheet.save(out)
    notes.append(f'Contact sheet written to {out}.')

print('Checks failed:' if fails else f'All checks passed. {len(inst_ids)} institutions, {len(var_ids)} variants, {len(listed)} files.')
for m in fails: print('  FAIL ', m)
for m in notes: print('  note ', m)
sys.exit(1 if fails else 0)
