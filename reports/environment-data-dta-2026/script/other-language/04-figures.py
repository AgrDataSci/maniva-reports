"""Figures of the report, from the result tables in output/.

Status: tested on the live data, 2026-12-10.

Usage, from the report folder
    uv run --with matplotlib --with pandas --with pyarrow --with geopandas --with pyyaml \
        python script/other-language/04-figures.py <work folder> <natural earth folder>

Run 07-maps-cover.py first; it writes the farm counts per cell that Figure 1 maps.

Colours come from the theme the report names. Each figure writes the numbers it draws to
output/figure-data/.
"""
import os
import sys

import matplotlib
import pandas as pd
import yaml

matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = os.path.join('..', '..')
theme = yaml.safe_load(open(os.path.join(root, 'themes', yaml.safe_load(open('report.yml'))['theme'] + '.yml')))
charts, colours = theme['charts'], theme['colours']
plt.rcParams.update({'font.family': ['Arial', 'Liberation Sans'],  # Liberation Sans has the metrics of Arial
                     'font.size': 8.5, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': colours['muted'], 'axes.labelcolor': colours['ink'], 'xtick.color': colours['ink'],
                     'ytick.color': colours['ink'], 'axes.titlesize': 9, 'axes.titleweight': 'bold'})
figures, data = os.path.join('output', 'figures'), os.path.join('output', 'figure-data')
os.makedirs(figures, exist_ok=True)
os.makedirs(data, exist_ok=True)
early, late = charts['single_light'], charts['single']
# the locator maps need the points and boundaries kept outside the report, see 07-maps-cover.py
work, natural_earth = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join('script', 'other-language'))
maps = __import__('07-maps-cover')

# Figure 2, warmer nights in the Brazilian capitals --------------------------------------
cap = pd.read_csv(os.path.join('output', 'tables', 'brazil-capitals.csv')).sort_values('warm_night_pct_2016-2025')
cap[['id', 'capital', 'warm_night_pct_2000-2009', 'warm_night_pct_2016-2025', 'mean_tmin_c_change']].to_csv(
    os.path.join(data, 'fig02-brazil-nights.csv'), index=False)
fig, (left, right) = plt.subplots(1, 2, figsize=(6.5, 5.2), sharey=True, gridspec_kw={'width_ratios': [3, 2], 'wspace': 0.08})
y = range(len(cap))
left.hlines(y, cap['warm_night_pct_2000-2009'], cap['warm_night_pct_2016-2025'], color=colours['rule'], lw=2.2, zorder=1)
left.scatter(cap['warm_night_pct_2000-2009'], y, color=early, s=22, zorder=2, label='2000 to 2009')
left.scatter(cap['warm_night_pct_2016-2025'], y, color=late, s=22, zorder=3, label='2016 to 2025')
left.set_yticks(list(y), cap.capital)
left.set_xlabel('Nights above the 2000 to 2009 90th percentile (%)')
left.set_title('Unusually warm nights', loc='left')
left.legend(frameon=False, loc='upper left', ncol=2, bbox_to_anchor=(0.12, 1.0))
left.set_ylim(-0.7, len(cap) + 0.8)
change = cap.mean_tmin_c_change
right.barh(list(y), change, color=[late if v > 0 else charts['negative'] for v in change], height=0.65)
right.axvline(0, color=colours['muted'], lw=0.6)
right.set_xlabel('Change in mean Tmin (°C)')
right.set_title('Mean night temperature', loc='left')
right.tick_params(axis='y', length=0)
inset = left.inset_axes([0.56, 0.02, 0.46, 0.36])
located = cap.merge(pd.read_csv(os.path.join(work, 'brazil-points.csv'))[['id', 'lat', 'lon']], on='id')
maps.draw_brazil(inset, natural_earth, located)
# the definition sits on the figure itself, so it travels with the image when the figure is shared alone
fig.text(0.125, -0.02, 'An unusually warm night has a minimum temperature above the city\'s 90th percentile for the same month in\n2000 to 2009, so about 1 night in 10 at first. Tropical nights, above 25 °C, are a different index. CHIRTS-ERA5.',
         ha='left', va='top', fontsize=7.5, color=colours['muted'])
fig.savefig(os.path.join(figures, 'fig02-brazil-nights.png'), dpi=300, bbox_inches='tight')
plt.close(fig)

# Figure 1, exposure after planting at the groundnut sites --------------------------------
exp = pd.read_csv(os.path.join('output', 'tables', 'groundnut-exposure.csv'))
exp.to_csv(os.path.join(data, 'fig01-groundnut-exposure.csv'), index=False)
order = ['Rtotal', 'MLDS', 'R20mm', 'SU', 'maxDT', 'DTR']
fig = plt.figure(figsize=(7.6, 3.6))
grid = fig.add_gridspec(2, 4, width_ratios=[1.25, 1, 1, 1])
tanzania = fig.add_subplot(grid[:, 0])
maps.draw_tanzania(tanzania, natural_earth, pd.read_csv(os.path.join(data, 'fig01-groundnut-map-cells.csv')))
tanzania.set_title('Farms per half-degree cell', loc='left', fontsize=8.2)
tanzania.set_anchor('N')
for farms in (5, 20):
    tanzania.scatter([], [], s=farms * 4, color=charts['single'], alpha=0.75, edgecolor='white', label=f'{farms} farms')
tanzania.legend(frameon=False, loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=2, fontsize=7.5, handletextpad=0.2)
axes = [fig.add_subplot(grid[i // 3, 1 + i % 3]) for i in range(6)]
for ax, index in zip(axes, order):
    part = exp[exp['index'] == index].sort_values('window_days')
    for row, (_, r) in enumerate(part.iterrows()):
        colour = early if r.window_days == 30 else late
        ax.hlines(row, r.p10, r.p90, color=colour, lw=2.5)
        ax.scatter(r['median'], row, color='white', edgecolor=colour, s=36, zorder=3, linewidth=1.6)
    ax.set_yticks([0, 1], ['30 days', '90 days'])
    ax.set_ylim(-0.6, 1.6)
    ax.set_title(part.label.iloc[0], loc='left', fontsize=8.2)
fig.tight_layout(h_pad=1.4)
fig.savefig(os.path.join(figures, 'fig01-groundnut-exposure.png'), dpi=300, bbox_inches='tight')
plt.close(fig)

# Figure 3, the same request from the cloud stores and from the producer's server ---------
speed = pd.read_csv(os.path.join('output', 'tables', 'speed.csv'))
speed.to_csv(os.path.join(data, 'fig03-speed.csv'), index=False)
fig, ax = plt.subplots(figsize=(6.5, 1.9))
names = {'chirps-rainfall': 'CHIRPS rainfall', 'chirts-temperature': 'CHIRTS-ERA5 temperature'}
rows = []
for skill in names:
    for route in ('producer server', 'cloud store'):
        r = speed[(speed.skill == skill) & (speed.route == route)].iloc[0]
        rows.append((f'{names[skill]}, {route}', r.seconds_per_point_year, late if route == 'cloud store' else charts['not_different']))
rows = rows[::-1]
ax.barh(range(len(rows)), [r[1] for r in rows], color=[r[2] for r in rows], height=0.6)
for i, r in enumerate(rows):
    ax.text(r[1] + 0.8, i, f'{r[1]:.1f} s', va='center', fontsize=8)
ax.set_yticks(range(len(rows)), [r[0] for r in rows])
ax.set_xlabel('Seconds per point-year of daily data')
fig.savefig(os.path.join(figures, 'fig03-speed.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print(sorted(os.listdir(figures)))
