# /// script
# requires-python = ">=3.12"
# dependencies = ["requests"]
# ///
"""The size of the yearly files a full download of 2000 to 2025 would take from the producer's server.

Status: tested on the live data, 2026-12-10.

Usage, from the report folder
    uv run script/other-language/03-download-size.py

Reads only the HTTP headers. The server allows a few requests a second, so it waits between them.
"""
import csv
import os
import time

import requests

files = [('CHIRPS v3 rainfall', f'https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/rnl/netcdf/byYear/chirps-v3.0.rnl.{y}.days_p05.nc') for y in range(2000, 2026)]
files += [(f'CHIRTS-ERA5 {v}', f'https://data.chc.ucsb.edu/experimental/CHIRTS-ERA5/{v.lower()}/netcdf/daily/CHIRTS-ERA5.daily_{v}.{y}.nc') for v in ('Tmax', 'Tmin') for y in range(2000, 2026)]
sizes = {}
for product, url in files:
    for attempt in range(6):
        head = requests.head(url, allow_redirects=True, timeout=60)
        if head.status_code != 429:
            break
        time.sleep(2 ** attempt * 5)
    head.raise_for_status()
    sizes.setdefault(product, []).append(int(head.headers['Content-Length']))
    time.sleep(1)
with open(os.path.join('output', 'tables', 'download-size.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['product', 'years', 'files', 'gigabytes'])
    for product, s in sizes.items():
        w.writerow([product, '2000-2025', len(s), f'{sum(s) / 1e9:.1f}'])
print(open(os.path.join('output', 'tables', 'download-size.csv')).read())
