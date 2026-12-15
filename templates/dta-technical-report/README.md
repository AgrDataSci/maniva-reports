# Technical report template, CGIAR Accelerator on Digital Transformation

A technical report of the CGIAR Accelerator on Digital Transformation presents one piece of work, such as a tool, a dataset or an analysis, for CGIAR Science Programs and partners. This template sets the layout of the Accelerator's draft template for technical reports (version 1). "TECHNICAL REPORT" and the Accelerator with its web address run in the header and footer of every page. The first page carries the short logo of the Accelerator, the title, the authors with lettered affiliations, and an info column beside the executive summary. Numbered sections follow in two columns, and the report closes with the statement of the Accelerator on review, licence and the CGIAR Trust Fund.

**Source.** A maniva template, with the layout of the draft template for technical reports of the CGIAR Accelerator on Digital Transformation, version 1, which CGIAR communications shared with the team in December 2026. Rules in `logos/brands/cgiar.md`.

## Use it

1. Copy this folder to `reports/<topic>-<year>/`, all lowercase. Git ignores `reports/`.
2. Delete the `template` block of `report.yml` and fill the rest, including `info` and each author's institution.
3. Write the text in `content/report.md`, with every number from a file in `output/`.
4. Render with `python3 script/render.py reports/<folder>` and check with `tests/check-report.py`. The R renderer does not build this layout yet.

## What is in this folder

| Path | Content |
|---|---|
| `report.yml` | Settings of the layout, the info column and the authors with their affiliations |
| `content/report.md` | Section structure and model wording, with placeholders |
| `decisions/README.md` | Note for the choices behind the numbers |
