"""Headline numbers and the display tables of the report, from the tables in output/.

Status: tested on the live data, 2026-12-10.

Usage, from the report folder
    uv run --with pandas --with pyarrow python script/other-language/05-overview.py <work folder>

The work folder is read only to count the rows each fetch returned.
"""
import os
import sys

import pandas as pd

work = sys.argv[1]
tables = os.path.join('output', 'tables')
read = lambda name: pd.read_csv(os.path.join(tables, name))

timings = read('timings.csv')
files = {('brazil', 'rainfall'): 'brazil-rain', ('brazil', 'temperature'): 'brazil-temp', ('groundnut', 'rainfall'): 'groundnut-rain',
         ('groundnut', 'temperature'): 'groundnut-temp', ('groundnut', 'elevation'): 'groundnut-elevation', ('groundnut', 'soil'): 'groundnut-soil'}
timings['rows'] = [len(pd.read_parquet(os.path.join(work, files[(c, l)] + '.parquet'))) for c, l in zip(timings['case'], timings['layer'])]
layers = timings.rename(columns={'case': 'Case', 'layer': 'Layer', 'source': 'Source', 'points': 'Points', 'period': 'Period',
                                 'rows': 'Rows returned', 'seconds': 'Seconds'})
layers['Case'] = layers['Case'].map({'brazil': 'Brazil capitals', 'groundnut': 'Tanzania groundnut'})
layers['Rows returned'] = layers['Rows returned'].map('{:,}'.format)
layers[['Case', 'Layer', 'Source', 'Points', 'Period', 'Rows returned', 'Seconds']].to_csv(os.path.join(tables, 'table-layers.csv'), index=False)

context = read('groundnut-site-context.csv')
context.loc[context.variable == 'Elevation (m)', ['median', 'p10', 'p90']] = context.loc[context.variable == 'Elevation (m)', ['median', 'p10', 'p90']].round(0)
context.rename(columns={'variable': 'Variable', 'sites': 'Sites', 'median': 'Median', 'p10': '10th percentile', 'p90': '90th percentile'}).to_csv(
    os.path.join(tables, 'table-site-context.csv'), index=False)

speed = read('speed.csv').set_index(['skill', 'route'])
size = read('download-size.csv')
cap = read('brazil-capitals.csv')
check = read('reference-check.csv')
complete = read('groundnut-completeness.csv').iloc[0]
points = read('points.csv')
ratio = lambda skill: speed.loc[(skill, 'producer server'), 'seconds'] / speed.loc[(skill, 'cloud store'), 'seconds']
groundnut = timings[timings['case'] == 'groundnut']
natal = cap.set_index('id').loc['RN']
overview = [
    ('brazil_capitals', len(cap)),
    ('brazil_capital_days', int(timings.loc[(timings['case'] == 'brazil') & (timings.layer == 'rainfall'), 'rows'].iloc[0])),
    ('brazil_rain_seconds', timings.loc[(timings['case'] == 'brazil') & (timings.layer == 'rainfall'), 'seconds'].iloc[0]),
    ('brazil_temperature_seconds', timings.loc[(timings['case'] == 'brazil') & (timings.layer == 'temperature'), 'seconds'].iloc[0]),
    ('capitals_more_warm_nights', int((cap.warm_night_pct_change > 0).sum())),
    ('capitals_higher_mean_tmin', int((cap.mean_tmin_c_change > 0).sum())),
    ('natal_warm_nights_2000_2009', round(natal['warm_night_pct_2000-2009'], 1)),
    ('natal_warm_nights_2016_2025', round(natal['warm_night_pct_2016-2025'], 1)),
    ('natal_tmin_change', natal.mean_tmin_c_change),
    ('groundnut_sites_total', int(points.loc[points.units == 'sites in the trial', 'n'].iloc[0])),
    ('groundnut_sites_linked', int(complete.sites)),
    ('groundnut_daily_rows', int(complete.rain_rows)),
    ('groundnut_missing_values', int(complete.rain_missing + complete.temp_missing)),
    ('groundnut_all_layers_seconds', round(groundnut.seconds.sum(), 1)),
    ('speedup_rainfall', round(ratio('chirps-rainfall'))),
    ('speedup_temperature', round(ratio('chirts-temperature'))),
    ('full_download_gigabytes', round(size.gigabytes.sum())),
    ('reference_values_matched', f'{int(check.ok.sum())} of {len(check)}'),
]
exposure = read('groundnut-exposure.csv').set_index(['window_days', 'index'])
for index in ('Rtotal', 'MLDS', 'SU'):
    for stat in ('median', 'p10', 'p90'):
        overview.append((f'{index.lower()}_{stat}', round(exposure.loc[(90, index), stat])))
context_by = context.set_index('variable')
overview += [('elevation_p10', round(context_by.loc['Elevation (m)', 'p10'])), ('elevation_p90', round(context_by.loc['Elevation (m)', 'p90']))]
by_id = cap.set_index('id')
overview += [('belem_tr_early', by_id.loc['PA', 'tropical_nights_per_year_2000-2009']), ('belem_tr_late', by_id.loc['PA', 'tropical_nights_per_year_2016-2025']),
             ('boavista_tr_early', by_id.loc['RR', 'tropical_nights_per_year_2000-2009']), ('boavista_tr_late', by_id.loc['RR', 'tropical_nights_per_year_2016-2025'])]
overview += [('first_planting', pd.Timestamp(complete.first_planting).strftime('%-d %B %Y')), ('last_planting', pd.Timestamp(complete.last_planting).strftime('%-d %B %Y')),
             ('groundnut_sites_left_out', int(points.loc[points.units == 'sites in the trial', 'n'].iloc[0]) - int(complete.sites)),
             ('all_fetch_minutes', round(timings.seconds.sum() / 60))]
overview += [('store_rain_s', speed.loc[('chirps-rainfall', 'cloud store'), 'seconds_per_point_year']),
             ('store_temp_s', speed.loc[('chirts-temperature', 'cloud store'), 'seconds_per_point_year']),
             ('server_rain_s', speed.loc[('chirps-rainfall', 'producer server'), 'seconds_per_point_year']),
             ('server_temp_s', speed.loc[('chirts-temperature', 'producer server'), 'seconds_per_point_year'])]
# agreement of the two routes, the months up to the first month with a day off by more than 0.1
agree = read('speed-agreement.csv')
rain, temp = agree[agree.variable == 'precip_mm'].sort_values('month'), agree[agree.variable == 'tmax_c']
first_off = rain[rain['days_over_0.1'] > 0].month.min()
before = rain[rain.month < first_off]
overview += [('temp_max_diff', f"{temp.max_abs_difference.max():.2g}"), ('rain_max_diff', f"{rain.max_abs_difference.max():.1f}"),
             ('rain_max_diff_early', f"{before.max_abs_difference.max():.2g}"),
             ('rain_agree_until', pd.Timestamp(before.month.max() + '-01').strftime('%B %Y')),
             ('rain_months_off', int((rain['days_over_0.1'] > 0).sum())), ('rain_months', len(rain))]
pd.DataFrame(overview, columns=['key', 'value']).to_csv(os.path.join(tables, 'overview.csv'), index=False)
print(pd.DataFrame(overview).to_string())
