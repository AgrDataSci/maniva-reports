# Decisions for this report

- **Python instead of R.** R here lacked climatrends, so the indices come from pyclimatrends 1.3.0.0, after the reference check of the climate-hazards skill (66 of 66 values, `output/tables/reference-check.csv`). The report reaches the analysis level `python-checked`, decided on 11 December 2026, so it leaves draft without an R run.
- **Two measures that are not climatrends indices.** The mean daily minimum temperature per decade, and the share of unusually warm nights, above each capital's 2000 to 2009 90th percentile of Tmin for the same calendar month, with strict exceedance.
- **Windows.** Groundnut weather from the planting day (day 0) to day 89, with indices for days 0 to 29 and 0 to 89. No crop stage is assumed.
- **Sites.** Only sites with `geo_flag` ok and a planting date (141 of 154).
- **Speed test.** Three capitals (Manaus, Brasília, Porto Alegre), 2024 and 2025, both routes through the same selection code of the skills.
