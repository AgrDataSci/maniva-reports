# Environmental data access for research. AI-ready tools for weather, soil and elevation

Working paper of the CGIAR Accelerator for Digital Transformation, for CGSpace. It shows the environment-data layer of maniva in on-farm testing, linking weather, elevation and soil to an open tricot trial from tricot-data (TARI groundnut trial b22faa486952, Tanzania, 2020 to 2021) and placing that step in a breeding pipeline. It then shows the layer as a standalone tool (warmer nights in the 27 Brazilian state capitals, 2000 to 2025), and times it against the producer's own server.

**Status.** Approved by the authors on 11 December 2026. Analysis level `python-checked`, computed in Python because R here lacked climatrends. The indices come from pyclimatrends 1.3.0.0 after it matched 66 of 66 reference values of the climate-hazards skill.

**Data.** All open. CHIRPS v3, CHIRTS-ERA5, Copernicus DEM and SoilGrids 2.0 read through environment-data 0.1.0 on 10 December 2026. The trial from tricot-data, CC0 1.0. Capital points from CaiqueDourado/municipios-e-estados-do-brasil at commit 004b7cd, CC BY 4.0.

**Run**, from this folder, with a clone of environment-data and a work folder outside this one, since the groundnut tables hold one row per farm.

    python3 script/other-language/00-points.py <municipios.csv> <tricot-data>/data/groundnut/groundnut-TZA-b22faa486952.json <work>
    sh script/other-language/01-fetch.sh <environment-data> <work>
    uv run script/other-language/02-speed.py <environment-data> <work>
    uv run script/other-language/03-download-size.py
    uv run --with "pyclimatrends[parquet] @ git+https://github.com/AgrDataSci/pyclimatrends" python script/other-language/03-indices.py <environment-data> <work>
    uv run --with matplotlib --with pandas --with pyarrow --with geopandas --with rasterio --with pyyaml python script/other-language/07-maps-cover.py <work> <natural-earth> <chirps-v3.0.2025.tif>
    uv run --with matplotlib --with pandas --with pyarrow --with geopandas --with pyyaml python script/other-language/04-figures.py <work> <natural-earth>
    uv run --with pandas --with pyarrow python script/other-language/05-overview.py <work>
    python3 script/other-language/06-fill.py
    # from the repository root, with Chrome and pandoc on the PATH
    uv run --with markdown --with pyyaml --with pypdf python reports/environment-data-dta-2026/script/other-language/render.py reports/environment-data-dta-2026

`<natural-earth>` holds ne_50m_land.zip (version 4.1.0) and ne_50m_lakes.zip (version 5.0.0) from naturalearthdata.com. The maps draw coastlines and lakes only, with no borders. The maps count farms per half-degree cell, so no farm location is saved here.

Edit the text in `content/report.template.md`. `06-fill.py` fills its numbers from `output/tables/overview.csv` into `content/report.md`.

**What the results cannot support.** No trend or attribution test for Brazil, no claim about groundnut varieties, and speed figures from one network on one day.
