#!/bin/sh
# Fetch every layer the report uses with the environment-data skills, and time each fetch.
# Status: tested on the live data, 2026-12-10.
#
# Usage, from the report folder
#   sh script/other-language/01-fetch.sh <environment-data clone> <work folder>
# The daily and per-site outputs stay in the work folder, outside the report folder, since the
# groundnut tables hold one row per farm. Only the wall-clock times reach output/tables/timings.csv.
# Run each script once beforehand so that uv has its packages and installs are not timed.
set -eu
env_data=$1
work=$2
timings=output/tables/timings.csv
echo "case,layer,source,points,period,seconds" > "$timings"

now() { python3 -c 'import time; print(time.time())'; }
timed() {  # case layer source points period, then the command
  case_name=$1 layer=$2 source=$3 n=$4 period=$5
  shift 5
  began=$(now)
  "$@"
  ended=$(now)
  python3 -c "print('$case_name,$layer,$source,$n,$period,' + format($ended - $began, '.1f'))" >> "$timings"
}

skills=$env_data/skills
brazil=$work/brazil-points.csv
groundnut=$work/groundnut-points.csv
nb=$(($(wc -l < "$brazil") - 1))
ng=$(($(wc -l < "$groundnut") - 1))

timed brazil rainfall "CHIRPS v3" "$nb" "2000-2025" \
  uv run --quiet "$skills/chirps-rainfall/scripts/fetch.py" "$brazil" "$work/brazil-rain.parquet" --start 2000-01-01 --end 2025-12-31
timed brazil temperature "CHIRTS-ERA5" "$nb" "2000-2025" \
  uv run --quiet "$skills/chirts-temperature/scripts/fetch.py" "$brazil" "$work/brazil-temp.parquet" --start 2000-01-01 --end 2025-12-31
# 90 days per site, day 0 (planting) to day 89
timed groundnut rainfall "CHIRPS v3" "$ng" "90 days from planting" \
  uv run --quiet "$skills/chirps-rainfall/scripts/fetch.py" "$groundnut" "$work/groundnut-rain.parquet" --date-col planting_date --days 89
timed groundnut temperature "CHIRTS-ERA5" "$ng" "90 days from planting" \
  uv run --quiet "$skills/chirts-temperature/scripts/fetch.py" "$groundnut" "$work/groundnut-temp.parquet" --date-col planting_date --days 89
timed groundnut elevation "Copernicus DEM 90 m" "$ng" "static" \
  uv run --quiet "$skills/elevation/scripts/fetch.py" "$groundnut" "$work/groundnut-elevation.parquet"
timed groundnut soil "SoilGrids 2.0 1 km mean" "$ng" "static" \
  uv run --quiet "$skills/soilgrids-soil/scripts/fetch.py" "$groundnut" "$work/groundnut-soil.parquet"
cat "$timings"
