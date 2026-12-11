"""Fill the numbers of content/report.template.md from output/tables/overview.csv into content/report.md.

Status: tested on the live data, 2026-12-10.

Usage, from the report folder
    python3 script/other-language/06-fill.py

Every number in the text then comes from a result table. A placeholder with no value stops the script.
"""
import csv
import re

values = {r['key']: r['value'] for r in csv.DictReader(open('output/tables/overview.csv', encoding='utf-8'))}


def number(key):
    v = values[key]  # a KeyError names the missing value
    try:
        x = float(v)
    except ValueError:
        return v
    return f'{x:,.0f}' if x.is_integer() and abs(x) >= 1000 else (str(int(x)) if x.is_integer() else v)


text = open('content/report.template.md', encoding='utf-8').read()
text = re.sub(r'\{([a-z0-9_]+)\}', lambda m: number(m.group(1)), text)
open('content/report.md', 'w', encoding='utf-8').write(text)
print('content/report.md written')
