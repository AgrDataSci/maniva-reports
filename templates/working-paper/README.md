# Working paper template

A working paper argues one thing from evidence, for colleagues and partners, and is shorter and freer than an annual report. This template holds the structure, the section order and model wording of one working paper on a maniva tool, with every datum, figure and result taken out.

**Source.** Adapted from Youngberg B, de Sousa K. 2026. Environmental data access for research. AI-ready tools for weather, soil and elevation. Working Paper. CGIAR Accelerator for Digital Transformation. https://doi.org/10.5281/zenodo.25092615. No data of that paper are kept here.

## Use it

1. Copy this folder to `reports/<topic>-<year>/`, all lowercase. Git ignores `reports/`, so the paper never enters this repository.
2. Delete the `template` block of `report.yml` and fill the rest.
3. Write the analysis scripts of the paper in `script/other-language/` of your copy, or in R. Keep per-farm or per-person tables in a work folder outside the report folder, and write only summaries to `output/`.
4. Replace every `{placeholder}` in `content/report.md` with a value from `output/tables/overview.csv`. A short script can fill them, so the text and the numbers never drift apart.
5. Render with `python3 script/render.py reports/<folder>` and check with `tests/check-report.py`.

`templates/blank/content/working-paper.md` is the bare skeleton of the same type.

## What is in this folder

| Path | Content |
|---|---|
| `report.yml` | Settings of a working paper, and the source of the template |
| `content/report.md` | Section structure and model wording, with placeholders |
| `decisions/README.md` | Table for the choices behind the numbers |
