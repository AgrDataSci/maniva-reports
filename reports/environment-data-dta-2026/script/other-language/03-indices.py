"""Climate indices and summaries for both cases, from the environment-data outputs.

Status: tested on the live data, 2026-12-10.

Usage, from the report folder
    uv run --with "pyclimatrends[parquet] @ git+https://github.com/AgrDataSci/pyclimatrends" \
        python script/other-language/03-indices.py <environment-data clone> <work folder>

R is the source of truth for climatrends. R here lacks climatrends, so the indices come from
pyclimatrends, its Python port, after the reference check of the climate-hazards skill passes.
Two measures are the analyst's own and not climatrends indices, and the report names them:
the mean daily minimum temperature per decade, and the share of unusually warm nights, above the
city's 2000 to 2009 90th percentile of Tmin for the same calendar month. Per-farm values stay in
the work folder. Only summaries across sites reach output/.
"""
import csv
import os
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
import pyclimatrends as ct

env_data, work = sys.argv[1:3]
tables = os.path.join('output', 'tables')
os.makedirs(tables, exist_ok=True)

# 1. reference check of the climate-hazards skill, for the indices used here ------------
refs = os.path.join(env_data, 'skills', 'climate-hazards', 'references')
series = pd.read_csv(os.path.join(refs, 'reference_series.csv'))
expected = pd.read_csv(os.path.join(refs, 'reference_values.csv'))
expected = expected[expected['case'] == 'all_default']
first = series.groupby('id', sort=False).date.min()
span = series.groupby('id', sort=False).size().iloc[0]
rain = ct.from_environment_data(series, value='precip')
temp = ct.from_environment_data(series, value=('tmax', 'tmin'))
got = pd.concat([ct.rainfall(rain, day_one=list(first), span=span).assign(id=list(first.index)),
                 ct.temperature(temp, day_one=list(first), span=span).assign(id=list(first.index))])
got = got.melt(id_vars='id', var_name='index', value_name='got').dropna(subset=['got'])
check = expected.merge(got, on=['id', 'index'])
check['ok'] = np.abs(check.value - check.got) <= 1e-6 * np.maximum(1, np.abs(check.value))
check.to_csv(os.path.join(tables, 'reference-check.csv'), index=False)
print(f'reference check, {check.ok.sum()} of {len(check)} values match')
if not check.ok.all():
    sys.exit('pyclimatrends does not match the climatrends reference values, so no index is reported')

# 2. Brazil, warmer nights in the capitals ------------------------------------------------
temp = pd.read_parquet(os.path.join(work, 'brazil-temp.parquet'))
rain = pd.read_parquet(os.path.join(work, 'brazil-rain.parquet'))
names = pd.read_csv(os.path.join(work, 'brazil-points.csv'), dtype={'id': str}).set_index('id')
temp['date'] = pd.to_datetime(temp.date)
temp['month'] = temp.date.dt.month
periods = {'2000-2009': ('2000-01-01', '2009-12-31'), '2016-2025': ('2016-01-01', '2025-12-31')}
temp['period'] = np.select([temp.date.between(*map(pd.Timestamp, p)) for p in periods.values()], list(periods), None)
baseline = temp[temp.period == '2000-2009'].groupby(['id', 'month']).tmin_c.quantile(0.9).rename('p90')
temp = temp.join(baseline, on=['id', 'month'])
temp['warm'] = temp.tmin_c > temp.p90  # strict exceedance, so ties at the percentile do not count
by = temp.dropna(subset=['period']).groupby(['id', 'period'])
summary = pd.DataFrame({'mean_tmin': by.tmin_c.mean(), 'warm_share': by.warm.mean() * 100, 'days': by.size(),
                        'missing': by.tmin_c.apply(lambda s: s.isna().sum())}).unstack('period')

# climatrends TR (nights above 25 C) and MLDS per calendar year, then the mean per decade
whole = ct.from_environment_data(temp[['id', 'date', 'tmax_c', 'tmin_c']].assign(date=lambda d: d.date.dt.strftime('%Y-%m-%d')))
wet = ct.from_environment_data(rain)
ids = list(dict.fromkeys(temp.id))
yearly = []
for year in range(2000, 2026):
    days = (pd.Timestamp(f'{year}-12-31') - pd.Timestamp(f'{year}-01-01')).days + 1
    t = ct.temperature(whole, day_one=[f'{year}-01-01'] * len(ids), span=days)
    r = ct.rainfall(wet, day_one=[f'{year}-01-01'] * len(ids), span=days)
    yearly.append(pd.DataFrame({'id': ids, 'year': year, 'TR': t.TR.values, 'MLDS': r.MLDS.values, 'Rtotal': r.Rtotal.values}))
yearly = pd.concat(yearly)
yearly['period'] = np.where(yearly.year <= 2009, '2000-2009', np.where(yearly.year >= 2016, '2016-2025', None))
decade = yearly.dropna(subset=['period']).groupby(['id', 'period'])[['TR', 'MLDS', 'Rtotal']].mean().unstack('period')

out = pd.DataFrame(index=summary.index)
out['capital'] = names.loc[out.index, 'name']
out['region'] = names.loc[out.index, 'region']
for key, column in (('mean_tmin', 'mean_tmin_c'), ('warm_share', 'warm_night_pct')):
    for p in periods:
        out[f'{column}_{p}'] = summary[(key, p)].round(2)
    out[f'{column}_change'] = (summary[(key, '2016-2025')] - summary[(key, '2000-2009')]).round(2)
for key, column in (('TR', 'tropical_nights_per_year'), ('MLDS', 'longest_dry_spell_days'), ('Rtotal', 'wet_day_rain_mm')):
    for p in periods:
        out[f'{column}_{p}'] = decade[(key, p)].round(1)
out['days_per_period'] = summary[('days', '2000-2009')]
out['missing_days'] = summary['missing'].sum(axis=1)
out.reset_index().to_csv(os.path.join(tables, 'brazil-capitals.csv'), index=False)
out.reset_index()[['id', 'capital', 'mean_tmin_c_change', 'warm_night_pct_2000-2009', 'warm_night_pct_2016-2025']].to_csv(
    os.path.join('output', 'figure-data', 'fig02-brazil-nights.csv'), index=False)

# 3. Tanzania groundnut, exposure after planting -------------------------------------------
points = pd.read_csv(os.path.join(work, 'groundnut-points.csv'), dtype={'id': str})
g_rain = pd.read_parquet(os.path.join(work, 'groundnut-rain.parquet'))
g_temp = pd.read_parquet(os.path.join(work, 'groundnut-temp.parquet'))
g_rain['date'] = g_rain.date.astype(str)
g_temp['date'] = g_temp.date.astype(str)
order = list(dict.fromkeys(g_rain.id))
planting = points.set_index('id').loc[order, 'planting_date'].tolist()
rain_m = ct.from_environment_data(g_rain)
temp_a = ct.from_environment_data(g_temp)
assert list(rain_m.index) == order
labels = {'Rtotal': 'Wet-day rainfall (mm)', 'MLDS': 'Longest dry spell (days)', 'R20mm': 'Days with 20 mm or more',
          'SU': 'Days with Tmax above 30 °C', 'maxDT': 'Highest Tmax (°C)', 'DTR': 'Mean diurnal range (°C)'}
per_site, rows = [], []
for span in (30, 90):
    r = ct.rainfall(rain_m, day_one=planting, span=span)
    t = ct.temperature(temp_a, day_one=planting, span=span)
    both = pd.concat([r.reset_index(drop=True), t.reset_index(drop=True)], axis=1).assign(id=order, window=span)
    per_site.append(both)
    for index, label in labels.items():
        values = both[index].dropna()
        rows.append({'window_days': span, 'index': index, 'label': label, 'sites': len(values),
                     'median': round(values.median(), 1), 'p10': round(values.quantile(0.1), 1), 'p90': round(values.quantile(0.9), 1)})
pd.concat(per_site).to_csv(os.path.join(work, 'groundnut-indices.csv'), index=False)  # per farm, stays outside
exposure = pd.DataFrame(rows)
exposure.to_csv(os.path.join(tables, 'groundnut-exposure.csv'), index=False)
exposure.to_csv(os.path.join('output', 'figure-data', 'fig01-groundnut-exposure.csv'), index=False)

complete = {'rain_rows': len(g_rain), 'rain_missing': int(g_rain.precip_mm.isna().sum()),
            'temp_rows': len(g_temp), 'temp_missing': int(g_temp[['tmax_c', 'tmin_c']].isna().any(axis=1).sum()),
            'sites': g_rain.id.nunique(), 'first_planting': min(planting), 'last_planting': max(planting)}

# site context, elevation and topsoil, summarised across sites
elev = pd.read_parquet(os.path.join(work, 'groundnut-elevation.parquet'))
soil = pd.read_parquet(os.path.join(work, 'groundnut-soil.parquet'))
context = []
for label, values in (('Elevation (m)', elev.elevation_m), ('Clay, 0 to 5 cm (%)', soil.clay_0_5cm), ('Sand, 0 to 5 cm (%)', soil.sand_0_5cm),
                      ('Soil organic carbon, 0 to 5 cm (g/kg)', soil.soc_0_5cm), ('pH in water, 0 to 5 cm', soil.phh2o_0_5cm),
                      ('Total nitrogen, 0 to 5 cm (g/kg)', soil.nitrogen_0_5cm), ('CEC, 0 to 5 cm (cmol(c)/kg)', soil.cec_0_5cm)):
    v = values.dropna()
    context.append({'variable': label, 'sites': len(v), 'median': round(float(v.median()), 1), 'p10': round(float(v.quantile(0.1)), 1), 'p90': round(float(v.quantile(0.9)), 1)})
pd.DataFrame(context).to_csv(os.path.join(tables, 'groundnut-site-context.csv'), index=False)

with open(os.path.join(tables, 'groundnut-completeness.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(complete.keys())
    w.writerow(complete.values())
with open(os.path.join(tables, 'software.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['package', 'version'])
    for p in ('pyclimatrends', 'pandas', 'numpy'):
        w.writerow([p, version(p)])
print(exposure.to_string(), '\n', pd.DataFrame(context).to_string(), '\n', complete)
