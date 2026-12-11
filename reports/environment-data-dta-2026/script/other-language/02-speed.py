# /// script
# requires-python = ">=3.12"
# dependencies = ["xarray", "zarr>=3", "icechunk", "dask", "pandas", "pyarrow", "fsspec", "aiohttp", "aiohttp-retry", "h5netcdf", "h5py"]
# ///
"""Time the environment-data stores against the producer's own server for the same request.

Status: tested on the live data, 2026-12-10.

Usage, from the report folder
    uv run script/other-language/02-speed.py <environment-data clone> <work folder>

The comparison is the route analysts used before the cloud stores. The Climate Hazards Center
publishes CHIRPS and CHIRTS-ERA5 as one NetCDF file per year, and the skills fall back to reading
those files (--chc) when a store is blocked. Both routes run the same selection code here, on three
capitals over two years, so the times differ only by where the data are read.
03-download-size.py records the size of the files a full download would take.
"""
import csv
import importlib.util
import os
import sys
import time

import numpy as np
import pandas as pd

env_data, work = sys.argv[1:3]
tables = os.path.join('output', 'tables')


def load(skill):
    spec = importlib.util.spec_from_file_location(skill.replace('-', '_'), os.path.join(env_data, 'skills', skill, 'scripts', 'fetch.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


points = pd.read_csv(os.path.join(work, 'brazil-points.csv'), dtype={'id': str})
points = points[points.id.isin(['AM', 'DF', 'RS'])][['id', 'lat', 'lon']]
start, end = '2024-01-01', '2025-12-31'
point_years = len(points) * 2

rows, agreement = [], []
for skill, value in (('chirps-rainfall', 'precip_mm'), ('chirts-temperature', 'tmax_c')):
    module = load(skill)
    prepared, days = module.periods(module.validate_points(points), start, end, None)
    results = {}
    for route, opener in (('cloud store', lambda: module.open_store()), ('producer server', lambda: module.open_chc(prepared, days))):
        began = time.perf_counter()
        results[route] = module.daily(opener(), prepared, days)
        seconds = time.perf_counter() - began
        rows.append([skill, route, len(points), point_years, len(results[route]), f'{seconds:.1f}', f'{seconds / point_years:.1f}'])
        print(rows[-1], flush=True)
    # the two routes must return the same values, or the comparison means nothing. Agreement is
    # kept per calendar month, since the producer revises recent months
    both = results['cloud store'].merge(results['producer server'], on=['id', 'date'], suffixes=('_store', '_server'))
    both['difference'] = (both[value + '_store'] - both[value + '_server']).abs()
    both['month'] = pd.to_datetime(both.date).dt.strftime('%Y-%m')
    for month, part in both.groupby('month'):
        agreement.append([skill, value, month, len(part), f'{part.difference.max():.3g}', int((part.difference > 0.1).sum())])
    rows[-1].append(f'{both.difference.max():.3g}')
    rows[-2].append('')

with open(os.path.join(tables, 'speed.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['skill', 'route', 'points', 'point_years', 'rows', 'seconds', 'seconds_per_point_year', 'max_abs_difference'])
    w.writerows(rows)


with open(os.path.join(tables, 'speed-agreement.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['skill', 'variable', 'month', 'point_days', 'max_abs_difference', 'days_over_0.1'])
    w.writerows(agreement)
