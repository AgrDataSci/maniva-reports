"""Locator maps for Figures 1 and 2, and the cover image, a world map of rainfall in 2025.

Status: tested on the live data, 2026-12-11.

Usage, from the report folder
    uv run --with matplotlib --with pandas --with pyarrow --with geopandas --with rasterio --with pyyaml \
        python script/other-language/07-maps-cover.py <work folder> <natural earth folder> <chirps-v3.0.2025.tif>

The work folder holds the points that 00-points.py wrote. The rainfall file is the CHIRPS v3 total for 2025,
https://data.chc.ucsb.edu/products/CHIRPS/v3.0/annual/global/tifs/chirps-v3.0.2025.tif (66 MB, CHC file
dated 18 November 2026). The cover marks the Brazilian capitals and the farm cells, not the farms.
The Natural Earth folder holds ne_50m_land.zip and ne_50m_lakes.zip from naturalearthdata.com
(public domain). The maps show coastlines and lakes only, with no borders, so they take no position
on any boundary. Maps are drawn in Equal Earth: the cover in EPSG:8857, the two regional maps centred on
their own middle meridian so the land does not lean. Farms are counted per half-degree cell, so no farm location reaches output/.
04-figures.py imports draw_brazil and draw_tanzania to place the maps in Figures 1 and 2.
"""
import os
import sys

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd
import yaml
from matplotlib.colors import LinearSegmentedColormap, PowerNorm
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from shapely.geometry import Polygon

matplotlib.use('Agg')
import matplotlib.pyplot as plt

theme = yaml.safe_load(open(os.path.join('..', '..', 'themes', yaml.safe_load(open('report.yml'))['theme'] + '.yml')))
charts, colours = theme['charts'], theme['colours']
equal_earth = 'EPSG:8857'
water = '#E3EFF3'


def frame(ax, natural_earth, west, south, east, north):
    """Land and lakes only, with no national or state borders, in a box given in degrees.

    Returns the projection: Equal Earth centred on the box's middle meridian. EPSG:8857 is centred on
    Greenwich, and far from it the meridians lean, so Brazil came out skewed.
    """
    projection = f'+proj=eqearth +lon_0={(west + east) / 2} +datum=WGS84 +units=m'
    # clipped before projecting, as shapes that cross the far side of the re-centred globe smear across the map
    around = (west - 15, south - 15, east + 15, north + 15)
    land = gpd.read_file(os.path.join(natural_earth, 'ne_50m_land.zip')).clip(around).to_crs(projection)
    lakes = gpd.read_file(os.path.join(natural_earth, 'ne_50m_lakes.zip')).clip(around).to_crs(projection)
    land.plot(ax=ax, color=charts['map_focus'], edgecolor=charts['map_line'], linewidth=0.4)
    lakes.plot(ax=ax, color=water, edgecolor=charts['map_line'], linewidth=0.3)
    # the box is drawn with many points and then projected, as Equal Earth meridians curve
    box = Polygon([(west, y) for y in np.linspace(south, north, 50)] + [(east, y) for y in np.linspace(north, south, 50)])
    x_min, y_min, x_max, y_max = gpd.GeoSeries([box], crs=4326).to_crs(projection).total_bounds
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    # the sea keeps the axes background, so the map reads as a framed panel
    ax.set_facecolor(water)
    ax.set(xticks=[], yticks=[], xlabel='', ylabel='')
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_aspect('equal', adjustable='box')
    return projection


def draw_brazil(ax, natural_earth, capitals):
    """Capitals coloured by the change in the share of warm nights, in percentage points."""
    projection = frame(ax, natural_earth, -84, -40, -26, 12)
    points = gpd.GeoDataFrame(capitals, geometry=gpd.points_from_xy(capitals.lon, capitals.lat), crs=4326).to_crs(projection)
    shade = LinearSegmentedColormap.from_list('change', ['white', charts['single_light'], charts['single']])
    drawn = ax.scatter(points.geometry.x, points.geometry.y, c=points.warm_night_pct_change.clip(lower=0), cmap=shade,
                       vmin=0, vmax=20, s=16, edgecolor=colours['primary_dark'], linewidth=0.5, zorder=3)
    fewer = points[points.warm_night_pct_change < 0]
    ax.scatter(fewer.geometry.x, fewer.geometry.y, color=charts['negative'], s=16, edgecolor=colours['primary_dark'],
               linewidth=0.5, zorder=4)
    return drawn


def tanzania_cells(points):
    cells = points.assign(cell_lat=np.floor(points.lat * 2) / 2 + 0.25, cell_lon=np.floor(points.lon * 2) / 2 + 0.25)
    return cells.groupby(['cell_lat', 'cell_lon']).size().rename('farms').reset_index()


def draw_tanzania(ax, natural_earth, cells):
    """Farms counted per half-degree cell, circle area proportional to the count."""
    projection = frame(ax, natural_earth, 25, -16, 45, 4)
    points = gpd.GeoDataFrame(cells, geometry=gpd.points_from_xy(cells.cell_lon, cells.cell_lat), crs=4326).to_crs(projection)
    ax.scatter(points.geometry.x, points.geometry.y, s=points.farms * 4, color=charts['single'], alpha=0.75,
               edgecolor='white', linewidth=0.5, zorder=3)


if __name__ == '__main__':
    # only the cover reads the raster, so 04-figures.py can import the map functions without rasterio
    import rasterio
    from rasterio.warp import Resampling, calculate_default_transform, reproject

    work, natural_earth, rain_file = sys.argv[1], sys.argv[2], sys.argv[3]
    figures, data = os.path.join('output', 'figures'), os.path.join('output', 'figure-data')

    # farm counts per cell, the only form of the farm locations kept in the report
    cells = tanzania_cells(pd.read_csv(os.path.join(work, 'groundnut-points.csv')))
    cells.to_csv(os.path.join(data, 'fig02-groundnut-map-cells.csv'), index=False)

    # Cover: rainfall over 2025 for the whole world. A world map for one period is the case the point stores are
    # not built for, so it comes from the single yearly file the Climate Hazards Center publishes.
    with rasterio.open(rain_file) as source:
        transform, width, height = calculate_default_transform(source.crs, equal_earth, source.width, source.height,
                                                               *source.bounds, resolution=9000)
        rain = np.full((height, width), np.nan, dtype='float32')
        reproject(rasterio.band(source, 1), rain, src_nodata=-9999, dst_nodata=np.nan, dst_transform=transform,
                  dst_crs=equal_earth, resampling=Resampling.average)
    extent = [transform.c, transform.c + transform.a * width, transform.f + transform.e * height, transform.f]
    land = rain[np.isfinite(rain)]
    pd.DataFrame({'statistic': ['cells', 'p05_mm', 'p50_mm', 'p95_mm', 'colour_scale_top_mm'],
                  'value': [land.size, *np.percentile(land, [5, 50, 95]).round(0), 3500]}).to_csv(
        os.path.join(data, 'cover-rainfall-2025.csv'), index=False)

    edge = [(-180, y) for y in range(-90, 91)] + [(180, y) for y in range(90, -91, -1)]
    globe = gpd.GeoSeries([Polygon(edge)], crs=4326).to_crs(equal_earth).iloc[0]

    rainfall = LinearSegmentedColormap.from_list('rainfall', ['#F4F1E8', colours['cover_subtext'], charts['single_light'],
                                                              colours['primary'], colours['primary_dark']])
    fig = plt.figure(figsize=(4.72, 2.04))
    ax = fig.add_axes([0, 0, 1, 1])
    image = ax.imshow(rain, extent=extent, cmap=rainfall, norm=PowerNorm(0.5, 0, 3500), zorder=2)
    image.set_clip_path(PathPatch(Path(np.asarray(globe.exterior.coords)), transform=ax.transData))
    ax.set_xlim(-16.0e6, 16.2e6)
    ax.set_ylim(-6.6e6, 7.3e6)  # CHIRPS stops at 60 degrees, about 6.92e6 m in Equal Earth
    ax.set_axis_off()
    fig.savefig(os.path.join(figures, 'cover.png'), dpi=400, facecolor='white')
    plt.close(fig)
    print('cells', len(cells), 'farms', cells.farms.sum(), 'rainfall percentiles', np.percentile(land, [5, 50, 95]))
