# Environmental data access for research

## Key highlights

- **Two uses, no new code.** environment-data returns daily weather, elevation and soil for any list of places and dates. The same tools served on-farm testing in Tanzania and a climate study in Brazil.
- **On-farm testing.** {groundnut_sites_linked} groundnut farms got 90 days of weather from planting, plus elevation and soil, in {groundnut_all_layers_seconds} s. These are the inputs a breeding pipeline needs to explain where varieties do well.
- **Standalone use.** 26 years of daily rainfall and temperature for 27 Brazilian cities took {brazil_rain_seconds} s and {brazil_temperature_seconds} s to fetch.
- **Warmer nights.** Unusually warm nights became more common in {capitals_more_warm_nights} of 27 state capitals. In Natal they rose from {natal_warm_nights_2000_2009}% to {natal_warm_nights_2016_2025}% of nights.
- **Speed.** The same request ran {speedup_rainfall} times faster for rainfall and {speedup_temperature} times faster for temperature than from the data producer's server.

## Background

Weather, soil and terrain explain much of why a crop variety does well in one place and not another. Getting them for a list of farms has been slow. Analysts downloaded large files, learned each source's format and wrote code to extract their points. In a 2020 industry survey, data professionals reported spending almost half their working time, 45%, loading and cleaning data (Anaconda 2020).

maniva is an open commons of evidence, protocols, data and analysis for agricultural research (de Sousa et al. 2026). Its environmental layer, environment-data, reduces this to one step per source (Youngberg and de Sousa 2026). Each source is a skill, a short guide an AI assistant reads and a script it runs. The scripts read cloud stores, copies of the data built for point queries, so they download only what a request needs.

## Objective

This paper shows what environment-data, the environmental layer of maniva, does and what it saves. Two examples show its range. In on-farm testing, it adds the weather and soil each farm saw to a tricot groundnut trial in Tanzania, the step a breeding pipeline needs before it can link variety performance to the environment. On its own, it answers a climate question for Brazil's state capitals. A timing against the data producer's server shows the time saved.

## How the layer works

environment-data is part of the prototype AI-powered breeding tool of AI Phenotyping Recommender for Late-Stage Breeding, a package of the CGIAR Digital Transformation Accelerator. The tool brings on-farm trial data, socio-economic data, market demand and agroclimatic data together so that breeders can match late-stage varieties with farmer and market needs. This paper reports the package's third deliverable, the integration of the tool with agroclimatic data. The layer also works as a standalone tool for any data with a place and a date, which is why the second example has no trial behind it.

Every skill takes a table of points, each with an identifier, latitude and longitude. Weather skills also take a period, either shared or per point, such as from a planting date. Results join back to the user's data by identifier.

| Skill | What it returns | Source and resolution |
|---|---|---|
| chirps-rainfall | Daily rainfall | CHIRPS v3, about 5 km |
| chirts-temperature | Daily highest and lowest temperature | CHIRTS-ERA5, about 5 km |
| agera5-climate | Sunshine, humidity, wind and evaporation | AgERA5, about 10 km, free key |
| elevation | Height above sea level | Copernicus DEM, 90 m |
| soilgrids-soil | Soil texture, carbon, nitrogen, pH and more, by depth | SoilGrids 2.0, 250 m or 1 km |
| climate-hazards | Dry spells, heavy rain, hot days, warm nights, heat stress | climatrends indices (de Sousa et al. 2023), from any daily weather |

### Install the plugin first

To use the layer through an AI assistant, the user first installs the environment-data plugin. The plugin carries the skills and the server that fetches the data, and the assistant needs both for the layer to work. It installs in Claude, ChatGPT and Codex. In Claude Code it takes two commands.

    /plugin marketplace add AgrDataSci/environment-data
    /plugin install environment-data@agrdatasci

### Three ways to use it

- **Ask an AI assistant.** With the plugin installed, a user asks in plain words, such as "get daily rainfall for these farms for 90 days after planting". The skill tells the assistant which source fits, how to run the script and which caveats and citations to report.
- **From a chat app.** Where an assistant cannot run code or its network blocks the data, the server in the plugin fetches the same data for it, through the Model Context Protocol (MCP).
- **Without AI.** Each script runs on its own from the command line or inside a Python pipeline. This route needs no plugin, only the uv package manager.

Only AgERA5 needs an account. The whole Tanzania fetch was four commands.

    uv run skills/chirps-rainfall/scripts/fetch.py sites.csv rain.csv \
        --date-col planting_date --days 89
    uv run skills/chirts-temperature/scripts/fetch.py sites.csv temp.csv \
        --date-col planting_date --days 89
    uv run skills/elevation/scripts/fetch.py sites.csv elevation.csv
    uv run skills/soilgrids-soil/scripts/fetch.py sites.csv soil.csv

### Data for the two examples

The on-farm trial came from tricot-data, the data layer of maniva, read as one open file by its trial identifier (de Sousa et al. 2025). The Brazilian city points came from an open list of municipalities (Dourado 2026). Weather, elevation and soil for both came through environment-data.

## On-farm testing, groundnut in Tanzania

On-farm testing is the late stage of a breeding pipeline, where candidate varieties meet farmers' fields before a release decision. In a tricot trial each farmer grows three varieties and ranks them, and the analysis needs the weather each farm saw from its own planting date. We used a groundnut trial of the Tanzania Agricultural Research Institute (TARI). Daudi et al. (2026) report the results.

Of the trial's {groundnut_sites_total} farms, {groundnut_sites_linked} had usable coordinates and a planting date, between {first_planting} and {last_planting}. Each got 90 days of rainfall and temperature from planting, summarised for the first 30 and 90 days.

![Weather after planting at the groundnut sites](output/figures/fig01-groundnut-exposure.png)

*Figure 1. Left, farms counted per half-degree cell. Right, weather in the first 30 and 90 days after planting at {groundnut_sites_linked} groundnut farms. In the charts, circles mark the middle farm and bars the middle 80% of farms. Wet days have at least 1 mm of rain, a dry spell is a run of days below 1 mm, and a hot day exceeds 30 °C. CHIRPS v3 (Funk et al. 2026) and CHIRTS-ERA5 (Climate Hazards Center 2024).*

Farms in the same season saw different weather. In the first 90 days the middle farm got {rtotal_median} mm of rain, and most got between {rtotal_p10} and {rtotal_p90} mm. The longest dry spell ranged from {mlds_p10} to {mlds_p90} days, and hot days from {su_p10} to {su_p90}. A spread this wide within one season is what lets a breeder ask whether variety rankings change with the weather.

Most farms lie between {elevation_p10} and {elevation_p90} m above sea level, on sandy, slightly acid soils (Table 1).

<!-- insert: output/tables/table-site-context.csv -->

*Table 1. Elevation and topsoil (0 to 5 cm) at the published farm points, which lie within 800 m of each farm for privacy. Copernicus DEM GLO-90 and SoilGrids 2.0.*

### Where the layer sits in a breeding pipeline

The layer fills the step between collecting on-farm data and deciding which varieties to advance. For this trial the pipeline runs as follows.

1. **Trial data.** Farmers' rankings, planting dates and farm points, collected in ClimMob and published in tricot-data.
2. **Environment.** environment-data adds rainfall, temperature, elevation and soil per farm, each from its own planting date.
3. **Indices.** climate-hazards turns the daily series into indices per crop stage, such as the longest dry spell or the number of hot days.
4. **Variety response.** Plackett-Luce trees split the farms by these indices and show where variety rankings change, following the maniva decision record on climate data in tricot-analysis-workflows (de Sousa 2026c).
5. **Decision.** The breeding team sees which varieties hold their rank under dry spells or heat, chooses which to advance or recommend for release and for which environments, and plans where to place the next set of trials.

This paper covers steps 1 to 3 for the groundnut trial and stops before step 4, so it makes no claim about groundnut varieties. Daudi et al. (2026) analysed this trial's farmer preferences without weather data. Step 4 on this trial is the next use case.

## On its own, warmer nights in Brazil

The same tools answer questions with no trial behind them. Nights in Brazil's state capitals have warmed, most in the north and northeast. We fetched daily temperature for the 26 state capitals and Brasília from 2000 to 2025, with no missing days, and compared 2000 to 2009 with 2016 to 2025.

We call a night unusually warm if it beats 90% of nights in the same month of 2000 to 2009, so about 1 in 10 qualified at first. By 2016 to 2025 that share had risen in {capitals_more_warm_nights} capitals, and average night temperature in {capitals_higher_mean_tmin} (Figure 2). Natal changed most, from {natal_warm_nights_2000_2009}% to {natal_warm_nights_2016_2025}% of nights. Campo Grande was the only capital with fewer.

![Warm nights in the Brazilian capitals](output/figures/fig02-brazil-nights.png)

*Figure 2. Left, share of unusually warm nights in each decade, with the capitals on the map shaded by the rise (darker is a larger rise, yellow is Campo Grande). Right, change in average night temperature. A night is unusually warm when it beats the city's 90th percentile for that month in 2000 to 2009. CHIRTS-ERA5 (Climate Hazards Center 2024).*

Tropical nights, above 25 °C in climatrends (de Sousa et al. 2023), also rose in the north. Belém went from {belem_tr_early} to {belem_tr_late} a year, and Boa Vista from {boavista_tr_early} to {boavista_tr_late}.

## Speed

Every fetch for both examples took about {all_fetch_minutes} minutes in total, most of it for Brazil's 26 years of temperature. Each layer for the Tanzania trial took a few seconds. The usual route reads yearly files from the server of the Climate Hazards Center, which produces CHIRPS and CHIRTS. For the same request, one year of daily rainfall for one point took {store_rain_s} s from the cloud store and {server_rain_s} s from the producer's server, and temperature took {store_temp_s} s and {server_temp_s} s (Figure 3).

![Seconds per point-year](output/figures/fig03-speed.png)

*Figure 3. Seconds to read one year of daily data for one point, from the cloud stores environment-data uses and from the producer's server. Three cities, 2024 and 2025, on a laptop on an institutional network, 10 December 2026. Times vary with the network.*

## Why it matters

Environmental data explain results, but few teams have had the time or skills to attach them. The layer removes that step. Breeding teams can add the weather each farm saw to every on-farm trial, which makes it possible to study how varieties respond to drought, heat and rain across hundreds of farms before deciding what to release. The Climate Action team and others can do the same with any data that has a place and a date, such as agronomy trials, ecological records or household surveys, where privacy allows.

It also makes the work repeatable. Every request runs the same code on the same sources and returns the source, grid and dates with the values, so results can be found, checked and reused, as the FAIR principles ask (Wilkinson et al. 2016). Nothing large is downloaded or stored. Used with the FAIR analysis template of maniva (de Sousa and Laporte 2026), the fetched data, the code and the results sit in one documented project that people and AI assistants can rerun and cite.

This matters more as AI assistants take on data work. An assistant can write code to read a cloud store, but language models also produce fluent, confident errors (Ji et al. 2023), and in climate data an error can look like a plausible number. CHIRPS stores rainfall per second, not per day. Its latitudes run north to south, and sea cells are empty. Several climate indices share a name with a literature index but not its definition. The skills tell the assistant each of these, ask it to report gaps rather than fill them, and require the source and caveats with every value, so a user who does not code gets data they can check and cite.

## Limitations and next steps

Values are estimates for a grid cell of about 5 km, not station readings. The groundnut results cover one trial in one season and say nothing about varieties. The Brazil comparison is descriptive, uses one point per city and does not test causes. The speed test used three points on one network. The layer's own tests run offline on every change, and a weekly check confirms each data store still answers.

AgERA5 was not tested, as no access key was available. Climate indices came from pyclimatrends, the Python version of climatrends, after it matched {reference_values_matched} reference values. A run in R would make this paper final. District boundaries and future climate are the next skills planned.

## Data and code availability

All data are open and were read through environment-data 0.1.0 (Youngberg and de Sousa 2026) on 10 December 2026.

- **Rainfall.** UCSB Climate Hazards Center CHIRPS version 3.0 data processed by dynamical.org from the Climate Hazards Center data archive (Funk et al. 2026), CC BY 4.0.
- **Temperature.** CHIRTS-ERA5 from the Climate Hazards Center (Climate Hazards Center 2024; Funk et al. 2019; Verdin et al. 2020), CC BY 4.0, read from the copy the CGIAR Climate Data Hub keeps on Hugging Face.
- **Elevation.** Copernicus DEM GLO-90 (European Space Agency and Sinergise 2021), read from the Registry of Open Data on AWS. Produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
- **Soil.** SoilGrids 2.0 from ISRIC World Soil Information (Poggio et al. 2021), CC BY 4.0, read from the 1 km copy the CGIAR Climate Data Hub keeps on Hugging Face.
- **Trial.** Groundnut trial b22faa486952 from tricot-data, the data layer of maniva (de Sousa et al. 2025), CC0 1.0, produced by TARI under principal investigator Happy Daudi.
- **City points.** Dourado (2026), CC BY 4.0, with base fields from kelvins/municipios-brasileiros (MIT).
- **Cover.** The CHIRPS v3 yearly total for 2025 (Funk et al. 2026), one world file downloaded from the Climate Hazards Center archive on 11 December 2026, not read through environment-data.
- **Maps.** Coastlines and lakes from Natural Earth 1:50m (Natural Earth 2018–2021), public domain, drawn in the Equal Earth projection. The maps show no national or state borders.

Climate indices came from pyclimatrends 1.3.0.0 (de Sousa 2026a), the Python port of climatrends (de Sousa et al. 2023). The paper follows the maniva-reports standard (de Sousa 2026b). Code, result tables and figure data are in this paper's folder in maniva-reports, without per-farm tables.

## References

- Anaconda. 2020. 2020 State of Data Science. Moving from hype toward maturity. Anaconda Inc. https://know.anaconda.com/rs/387-XNW-688/images/Anaconda-SODS-Report-2020-Final.pdf
- Climate Hazards Center, University of California, Santa Barbara. 2024. CHIRTS-ERA5. Climate Hazards Center InfraRed Temperature with Stations, ERA5-driven daily reconstruction. https://www.chc.ucsb.edu/data/chirtsdaily. Copy used: CGIAR Climate Data Hub, https://huggingface.co/datasets/CGIAR-CDH/chirts-era5-daily, accessed 10 December 2026.
- Daudi H, Bujiku AM, Oteng-Frimpong R, Mwololo J, Ojiewo CO, Rathore A, Das B, de Sousa K, Nabateregga M, van Etten J, Shimelis H. 2026. Analysis of genotype-by-environment interaction, farmers' preferences, and gender response in groundnut breeding in Tanzania using triadic comparison of technologies. Food and Energy Security. https://doi.org/10.1002/fes3.70228
- de Sousa K. 2026a. pyclimatrends. Climate variability indices for ecological and crop models in Python. Version 1.3.0.0. https://github.com/AgrDataSci/pyclimatrends
- de Sousa K. 2026b. maniva-reports. Technical reports from on-farm trial data in the maniva commons. Version 0.2.0. https://github.com/AgrDataSci/maniva-reports
- de Sousa K. 2026c. Climate and environmental data. Decision record, tricot-analysis-workflows. https://github.com/AgrDataSci/tricot-analysis-workflows/blob/main/decisions/climate-environment.md
- de Sousa K, Laporte M-A. 2026. A FAIR and project-oriented template for open science data workflows. Version 1.3. Zenodo. https://doi.org/10.5281/zenodo.15224388
- de Sousa K, Laporte M-A, Abate L, Abdulmalik RO, Abidin E, et al. 2025. Global multi-crop agricultural trial data supported by citizen science. tricot-data. Zenodo. https://doi.org/10.5281/zenodo.17112491, accessed 10 December 2026.
- de Sousa K, Laporte M-A, Youngberg B, Cremaschi A, Chase R, Rouard M, Guignon V, van Etten J. 2026. maniva. An open commons for agricultural research. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.24011051
- de Sousa K, van Etten J, Neby M, Solberg SØ. 2023. Climate variability indices for ecological and crop models in R: the climatrends package. Journal of Open Source Software 8(85), 4405. https://doi.org/10.21105/joss.04405
- Dourado C. 2026. Municípios e estados do Brasil. IBGE and SIAFI codes, DDD, time zones, coordinates and grammar. Version 1.2.0. https://github.com/CaiqueDourado/municipios-e-estados-do-brasil
- European Space Agency, Sinergise. 2021. Copernicus Global Digital Elevation Model, GLO-90. https://doi.org/10.5270/ESA-c5d3d65. Copy used: Registry of Open Data on AWS, https://registry.opendata.aws/copernicus-dem/
- Funk C, Peterson P, Harrison L, et al. 2026. The Climate Hazards Center Infrared Precipitation with Stations, Version 3. Scientific Data 13, 718. Data https://doi.org/10.15780/G2JQ0P. Copy used: dynamical.org, https://dynamical.org/catalog/ucsb-chc-chirps-analysis-final/
- Funk C, Peterson P, Peterson S, Shukla S, Davenport F, Michaelsen J, Knapp KR, Landsfeld M, Husak G, Harrison L, Rowland J, Budde M, Meiburg A, Dinku T, Pedreros D, Mata N. 2019. A high-resolution 1983–2016 Tmax climate data record based on infrared temperatures and stations by the Climate Hazard Center. Journal of Climate 32, 5639–5658. https://doi.org/10.1175/JCLI-D-18-0698.1
- Ji Z, Lee N, Frieske R, Yu T, Su D, Xu Y, Ishii E, Bang YJ, Madotto A, Fung P. 2023. Survey of hallucination in natural language generation. ACM Computing Surveys 55, 1–38. https://doi.org/10.1145/3571730
- Natural Earth. 2018–2021. Land, 1:50m, version 4.1.0 (2018), and lakes, 1:50m, version 5.0.0 (2021). https://www.naturalearthdata.com, accessed 11 December 2026.
- Poggio L, de Sousa LM, Batjes NH, Heuvelink GBM, Kempen B, Ribeiro E, Rossiter D. 2021. SoilGrids 2.0. Producing soil information for the globe with quantified spatial uncertainty. SOIL 7, 217–240. https://doi.org/10.5194/soil-7-217-2021. Copy used: CGIAR Climate Data Hub, https://huggingface.co/datasets/CGIAR-CDH/soilgrids-v2-1km
- Verdin A, Funk C, Peterson P, Landsfeld M, Tuholske C, Grace K. 2020. Development and validation of the CHIRTS-daily quasi-global high-resolution daily temperature data set. Scientific Data 7, 303. https://doi.org/10.1038/s41597-020-00643-7
- Wilkinson MD, Dumontier M, Aalbersberg IJ, Appleton G, Axton M, Baak A, et al. 2016. The FAIR Guiding Principles for scientific data management and stewardship. Scientific Data 3, 160018. https://doi.org/10.1038/sdata.2016.18
- Youngberg B, de Sousa K. 2026. Environmental data access for research. AI-ready tools for weather, soil and elevation. Version 0.1.0. Zenodo. https://doi.org/[DOI to be added at release]. Code https://github.com/AgrDataSci/environment-data
