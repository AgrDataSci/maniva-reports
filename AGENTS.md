# Instructions for AI agents

This repository holds the report standard, the page layout and the R workflow that the maniva suite uses to turn trial data, and any programme's own results, into technical and annual reports. Use it to produce a report the way the team would. `SKILL.md` has the procedure. This file has the rules.

## How to work with this repository

1. Read `SKILL.md`, then `docs/report-standard.md`. For an annual report, a key result story or anything meant for CGIAR, PRMS or CGSpace, also read `docs/annual-report-standard.md` and `docs/cgiar-reporting.md`. Read `docs/style-guide.md` before you lay out a page or draw a figure.
2. Take methods from [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows). Read the decision record a section names before you analyse anything for it. This repository never defines a method of its own.
3. Take data from [tricot-data](https://github.com/AgrDataSci/tricot-data), or from files the user supplies in the same format. For any other data, such as result lists, forms or indicators, use a module of `docs/inputs.md`. The data are read-only.
4. Work in one folder per report under `reports/`, copied from the template of its type in `templates/`. Git ignores `reports/`. This repository holds the rules and the inputs to produce reports, and no report. `tests/synthetic-example-annual/` runs on synthetic data from `tests/fixtures/` with known answers. After any change to the analysis code, run it and `tests/check-synthetic.py` or `tests/test-synthetic.R`.
5. Write maniva and tricot in lowercase, always, including headings, table cells and the start of a sentence. Never write "Maniva" or "Tricot". tricot stands for triadic comparison of technology options. Quote published titles exactly as printed.

## Rules

- Run `tests/preflight.py` before any analysis and `tests/check-report.py` before delivery. Offer only the files the check lists. Say the analysis level when you deliver. A report computed outside the R workflow is a draft, unless every Python step used the maniva ports or translations and matched reference values computed in R (level `python-checked`, with `parity_check` in `report.yml`).
- Deliver every report as a PDF and a Word file, with the report folder as a zip that `tests/check-report.py` writes to `output/`. The PDF shows the layout, and the Word file takes comments and edits.
- This repository writes reports. When the user asks for an analysis and not a report, follow tricot-analysis-workflows, which delivers the analysis as a zipped project in the template-repo-data-analysis layout.
- Every number in a report comes from a file in the report's `output/` folder, written by a script in the report folder or in `script/`. No number is typed from memory.
- Report a computed result only when the code ran. Run the analysis in Python by default and render with `script/render.py`, as steps 5 and 7 of `SKILL.md` say. Never install R. Mark the report as draft until the R scripts have run or the level is `python-checked`.
- Never show illustrative or hypothetical numbers as if they described the user's data.
- Never invent an author, affiliation, funder, grant number, DOI or ORCID. Leave it empty and tell the user.
- State the n behind each estimate and its uncertainty, in the text or in the table beside it.
- Separate what the data show from what the authors conclude and from what you infer.
- Keep the section on limitations in `content/report.md`. An author can leave it out of one rendered version through `exclude_sections` in `report.yml`.
- Never commit or push a report to this repository, on public data or not. Reports live in `reports/`, which git ignores, or in the repository of the work they describe. Do not copy participant-level data into a report folder. Read the trial files from their source.
- A published report joins this repository only as a template in `templates/`, with all its data, results, names, figures, tables, outputs and analysis scripts taken out, and with its CGSpace handle or DOI and an acknowledgement of its authors in `template` of `report.yml`. `tests/check-templates.py` fails otherwise. Follow "Add a template" in `templates/README.md`.
- Files derived per participant or per farm are participant-level data too. Per-farm weather series, pseudonymous submitter codes and per-farm statistics stay outside the report folder. A script takes their path as an argument and writes only summaries to `output/`.
- A zero plot weight is never a yield, and the harvest rank of a lost plot comes from the form. Follow `decisions/data-quality.md` in tricot-analysis-workflows before reporting measured yield or its agreement with rankings.
- In a data quality review, state each issue with its reach and its explanation, and write no verdict table. `docs/report-standard.md` has the rules.
- In a report computed outside R, use the Python ports of maniva (pyPlackettLuce, pygosset, pyclimatrends) and the Python translations of tricot-analysis-workflows, and name their versions. Name every index or threshold that is not the documented one, such as a weather index that is not from climatrends or pyclimatrends.
- Use logos only from `logos/` of this repository, or from files the user supplies. Pick them through `logos/registry.json`, by id. Do not download logos, and never redraw, trace or recolour one. When the institution has a `brand_guide` in the registry, read that file in `logos/brands/` and follow it. After any change to `logos/`, update the registry and run `tests/check-logos.py`.
- Do not present a theme as the official brand of an organisation. A theme is a set of colours and fonts the team chose.
- Print every reporting field, filled or empty. Suggest Impact Areas, SDGs (always with SDG 17) and the innovation readiness level only with the rules of `docs/annual-report-standard.md`, labelled as suggestions, never as a principal score. Never fill an outcome status, budget, trainee count, innovation use or policy change yourself.
- Write the data of every figure to `output/figure-data/`. The PDF embeds them as hidden text and attachments, and the Word file prints them in an annex.
- Never count trial participants as people trained. Trainees come from the programme, for completed trainings, in the four PRMS gender categories (women, men, non-binary, unknown), with what they learned.
- Write PRMS candidates for a reader who does not know the work. Titles of at most 30 words with no acronyms, descriptions of at most 300 words, public links only as evidence (DOI, CGSpace handle, never SharePoint or a local path), and no draft as a knowledge product. A report is a candidate only once approved and on CGSpace with a date in the reporting year. `docs/annual-report-standard.md` has the rules and `tests/check-report.py` fails a candidate that breaks them.
- Mark a report built on synthetic data with `synthetic: true` in `report.yml` and say so in its folder name, title and cover. Never mix synthetic and real data in one report.
- Every report generated with this repository cites maniva and maniva-reports, whatever its type, length or language. It says that the report was generated with AI through maniva, following the maniva-reports standard, with in-text citations of both, and lists both citations with their DOIs in the references (maniva 10.5281/zenodo.24011051, maniva-reports 10.5281/zenodo.25237044). The model sentence in `template/colophon.yml` is a guide. Translate it into the language of the report or adapt its wording, and set it in `colophon.generated_by`. See "Cite maniva and maniva-reports" in `SKILL.md`. `tests/check-report.py` fails a report that lacks either DOI.
- The colophon of every annual report carries that statement with both citations, and adds that the authors reviewed it once `approved` is true in `report.yml`.

## Conventions for new code

- R is the source of truth for the methods of the suite, and Python is what agents run. Use `=` for assignment in R.
- Use sf and ggplot2 for maps and figures.
- Draw every map in the Equal Earth projection (EPSG:8857, `+proj=eqearth`). Keep coordinates in WGS84 (EPSG:4326) for storage and calculations, and project only to draw, with `coord_sf(crs = sf::st_crs("EPSG:8857"), default_crs = sf::st_crs(4326))`.
- Pages take their colours and type from the theme, which follows the CGIAR Brand Guidelines and report templates (`logos/brands/cgiar.md`). Data figures follow the colour-blind safe rule of the suite. Never a green and red pair for two opposed series.
- Paths are relative to the repository root. A script takes the report folder as its first argument.
- Comments explain intent, choices and limits, not only the mechanics.
- Mark each script with a status label from tricot-analysis-workflows (historical, reviewed-not-executed, tested-on-synthetic-data, validated-against-original-results).

## Prose in reports

No em-dashes. No colons in running text. Assertive language and short paragraphs. Lead each section with its finding. Plain words for readers outside statistics, with the technical term given once.

## Related resources

- Entry point of the suite, [maniva](https://github.com/AgrDataSci/maniva)
- Methods in [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows)
- Trial data in [tricot-data](https://github.com/AgrDataSci/tricot-data)
- Evidence in [tricot-knowledge-base](https://github.com/AgrDataSci/tricot-knowledge-base)
- Protocols in [tricot-protocols](https://github.com/AgrDataSci/tricot-protocols)
- ClimMob project reports in [ClimMob-analysis](https://github.com/AgrDataSci/ClimMob-analysis)
- FAIR project layout in [template-repo-data-analysis](https://github.com/AgrDataSci/template-repo-data-analysis)
