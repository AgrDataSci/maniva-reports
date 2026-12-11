"""Build the point tables the environment-data skills read, for both cases of the report.

Status: tested on the live data, 2026-12-10.

Usage, from the repository root
    python3 00-points.py <municipios.csv> <groundnut trial json> <work folder>

The point tables go to the work folder, outside the report folder, since the trial table
holds one row per farm. Only counts reach output/.
"""
import csv
import json
import os
import sys

municipios, trial, work = sys.argv[1:4]
out_tables = os.path.join(os.path.dirname(__file__), '..', '..', 'output', 'tables')
os.makedirs(out_tables, exist_ok=True)

# Brazil, the 26 state capitals and Brasília, at the reference point of each municipality
capitals = [r for r in csv.DictReader(open(municipios, encoding='utf-8')) if r['is_capital'] == 'True']
with open(os.path.join(work, 'brazil-points.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['id', 'lat', 'lon', 'name', 'uf', 'region'])
    for r in sorted(capitals, key=lambda r: r['uf']):
        w.writerow([r['uf'], r['latitude'], r['longitude'], r['name'], r['uf'], r['region']])

# Tanzania groundnut, the sites whose coordinates the data managers flagged ok and that
# recorded a planting date. Displaced coordinates are fine for 5 km weather cells.
sites = json.load(open(trial, encoding='utf-8'))['site_data']
usable = [s for s in sites if s.get('geo_flag') == 'ok' and s.get('planting_date')]
with open(os.path.join(work, 'groundnut-points.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['id', 'lat', 'lon', 'planting_date'])
    for s in usable:
        w.writerow([s['site_id'], s['latitude'], s['longitude'], s['planting_date']])

flags = {}
for s in sites:
    key = (s.get('geo_flag'), bool(s.get('planting_date')))
    flags[key] = flags.get(key, 0) + 1
with open(os.path.join(out_tables, 'points.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['case', 'units', 'n'])
    w.writerow(['brazil', 'state capitals and Brasília', len(capitals)])
    w.writerow(['groundnut', 'sites in the trial', len(sites)])
    w.writerow(['groundnut', 'sites with usable coordinates and a planting date', len(usable)])
    for (flag, has_date), n in sorted(flags.items(), key=str):
        w.writerow(['groundnut', f'geo_flag {flag}, planting date {"recorded" if has_date else "missing"}', n])
print(len(capitals), 'capitals,', len(usable), 'of', len(sites), 'groundnut sites')
