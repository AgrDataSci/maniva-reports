---
name: maniva-reports
description: Use whenever a user asks for a report for CGIAR, PRMS, CGSpace or a donor, such as a technical report, trial or season report, annual report (Type 1), PRMS results or key result story. Works on tricot trials in tricot-data and on any programme's own results, forms or output lists with its context. Covers the report types, structure, analysis per section, wording, page layout and colour themes.
---

# maniva-reports

A report standard, a page layout and an R workflow that turn trial data in the [maniva](https://github.com/AgrDataSci/maniva) commons into a technical report people want to read. One trial file, or a set of them, goes in. A PDF and a Word file with a cover, key findings, variety rankings, figures and a data statement comes out.

The [maniva router](https://raw.githubusercontent.com/AgrDataSci/maniva/main/SKILL.md) sends every request for a report here, whatever the report is called. The methods come from [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows). The data format comes from [tricot-data](https://github.com/AgrDataSci/tricot-data). This skill adds how to tell the story and how to lay it out. It does not define methods of its own.

## Names

Write maniva and tricot in lowercase, always. That holds in headings, table cells, lists and at the start of a sentence, so never write "Maniva" or "Tricot". tricot stands for triadic comparison of technology options. Quote published titles exactly as printed.

## Use the live files

Once per conversation, before the first report, read the files you need from `https://raw.githubusercontent.com/AgrDataSci/maniva-reports/main/`. In Claude Code, where the skill is a git clone, run `git pull` instead. If you cannot reach the repository, say so in one short line and use the installed files.

| File | Read it when |
|---|---|
| [docs/report-standard.md](docs/report-standard.md) | Always. Sections, what each must show, wording rules, checks before delivery |
| [docs/style-guide.md](docs/style-guide.md) | You lay out the report or draw a figure |
| [docs/annual-report-standard.md](docs/annual-report-standard.md) | The report is an annual report, a key result story, or goes to CGIAR, PRMS or CGSpace |
| [docs/cgiar-reporting.md](docs/cgiar-reporting.md) | Same, to see which parts of the CGIAR formats maniva fills from data and which stay with the programme |
| [docs/inputs.md](docs/inputs.md) | The data are not tricot trials. Modules, the results.csv format, tag rules for text, private reports |
| [templates/](templates/) | You start a new report. A blank skeleton and one template per type, with model wording and no data |
| [templates/technical-report/](templates/technical-report/) | The report gives the results of a set of trials to partners and CGSpace |
| [templates/annual-report/](templates/annual-report/) | The report is an annual report of a programme for CGIAR and PRMS |
| [templates/dta-technical-report/](templates/dta-technical-report/) | The report is a technical report of the CGIAR Accelerator on Digital Transformation |
| [templates/policy-brief/](templates/policy-brief/) | The report is a policy brief of two pages for decision makers |
| [templates/working-paper/](templates/working-paper/) | The report is a working paper that argues one point from evidence |
| [tests/synthetic-example-annual/](tests/synthetic-example-annual/) | You change or test the code. Synthetic data with known answers, checked by `tests/check-synthetic.py` and `tests/test-synthetic.R` |

## How to work

1. **Settle the scope in one question.** Which trials, who reads the report, and which type it is. A technical report for partners and CGSpace (`technical`), an annual report of a programme for CGIAR and PRMS (`annual`), or one key result (`story`). When the user names CGIAR, PRMS, Type 1, annual reporting or a funder report, the type is `annual`. Take the trials from `datasets.csv` in tricot-data, or from files the user gives in the tricot-data format. If the data are not trials, such as a list of results, probe or survey forms, or indicator tables, use the results or forms module of `docs/inputs.md` and ask for the context the data lack. That analysis is descriptive only.
2. **Copy the template of the type** from `templates/` to `reports/<country>-<programme>-<year>/`, all lowercase, delete its `template` block and fill `report.yml`. Git ignores `reports/`, so the report never enters this repository, whatever its data. Replace every `{placeholder}` and every generic name, such as Crop A or Entry 1, with values from the user's data. Never invent an author, affiliation, funder, DOI or ORCID. Leave the field empty and tell the user.
3. **Run the preflight.** `python3 tests/preflight.py reports/<folder> <path to tricot-data>` before any analysis. It says which analysis level this session can reach (`r-workflow`, `draft` or `descriptive`), checks that the trial files carry the fields the workflow reads, applies the documented fallbacks for missing dates, and lists the quality flags to handle. Take field names from the tricot-data README and SKILL, never from a guess. Tell the user the level in one line before you start. If you read this repository through a connector and cannot run the script, apply its rules by hand from the docstring of `tests/preflight.py`, and treat the level as `draft` unless you ran the R scripts.
4. **Read the decision records** in tricot-analysis-workflows that the report standard names for each section, before any analysis.
5. **Run the analysis, in Python by default.** Use R (`Rscript script/01-analysis.R reports/<folder>` for the result tables in `output/`, then `script/02-figures.R` for the figures) only when `Rscript --version` answers and the packages load, or when the user asks for R. Never install R or spend turns making it work. Otherwise use Python with the maniva ports [pyPlackettLuce](https://github.com/AgrDataSci/pyPlackettLuce), [pygosset](https://github.com/AgrDataSci/pygosset) and [pyclimatrends](https://github.com/AgrDataSci/pyclimatrends), as "R and Python" in the tricot-analysis-workflows skill says. Where a section's method has a use case with `script/python/`, run that translation after its parity test rather than writing your own. Keep the code that produced the report in `script/other-language/` of the report folder, name the port versions, mark the report as draft, and never approximate a method with no faithful equivalent. The R scripts of this repository stay the source of truth. When every Python step used the ports or a translation and matched reference values computed in R, save that check as a CSV with an `ok` column in `output/tables/`, name it in `parity_check`, and set `analysis_level: python-checked` in `report.yml`. The report can then leave draft when the authors approve it.
6. **Write `content/report.md`** from the result tables, section by section, following the report standard. Every number in the text comes from a file in `output/`. Write for the reader named in step 1.
7. **Render.** `python3 script/render.py reports/<folder>` builds the PDF and the Word file with the theme named in `report.yml`. It needs the Python packages markdown and pyyaml, Google Chrome or Chromium for the PDF and pandoc for the Word file. Where R is installed, `Rscript script/03-render.R reports/<folder>` does the same. The PDF shows the layout, and the Word file is for comments and edits. If Chrome or pandoc is missing and cannot be installed, deliver the report folder with `content/report.md` and `output/`, give the render command, and say plainly that the PDF and Word file were not built.
8. **Check before delivery.** `python3 tests/check-report.py reports/<folder>` checks that the PDF and Word files exist, that every figure has its data, the prose rules and the machine-readable layer, and prints the files to deliver. Offer only the files it lists. Then run the rest of the checklist at the end of the report standard, and look at every page of the PDF.
9. **Deliver** the PDF, the Word file and the report folder as one zip file, with the analysis level in one line. `tests/check-report.py` writes the zip to `output/` and lists it. When the user works in their own clone of this repository, point to the folder instead of the zip. A `draft` report is a draft of a maniva report, never a maniva report, until the R scripts have run or it reaches `python-checked`. When the authors send back edits in Word, carry them into `content/report.md` and render again. Say what was computed, with what, and what the authors still need to confirm.

## Boundaries

- This skill writes reports. When the user asks for an analysis and not a report, follow [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows), which delivers the analysis as a zipped project in the [template-repo-data-analysis](https://github.com/AgrDataSci/template-repo-data-analysis) layout. A report folder follows that layout too, except that the trial data stay at their source.
- A report presents evidence from the data it names. It does not establish adoption, market share, willingness to pay or causal effects of climate.
- Report a computed result only when the code ran in this conversation. Never show illustrative numbers as if they described the user's data.
- Every report has a section on limitations. The author may hold it back from one version, and the file keeps it.
- The data are read-only. When you find an error in a trial file, help the user report it to the data managers through an issue in tricot-data, and say how you handled it in the report.
- For a report led by photographs, use the stories layout ("Stories layout" in `docs/style-guide.md`). Its photos come only from the cleared photos of tricot-workshop, each with its credit. Never write a quote for a real person.
- A review of data quality is a report type of its own in tone. Follow "Data quality reviews" in `docs/report-standard.md` and `decisions/data-quality.md` in tricot-analysis-workflows. State each issue with its reach and its explanation.
- Never commit or push a report to this repository, public data or not. Reports live in `reports/`, which git ignores, or in the repository of the work they describe, and are published on CGSpace or Zenodo. Do not copy participant-level data into the report folder.
- A report comes back to this repository only as a template, after it is published. Take out every datum, result, name of entry, place and person, every figure, table and output file and the analysis scripts, keep the structure and wording with `{placeholders}`, and record the CGSpace handle or DOI and the acknowledgement in `template.derived_from` and `template.acknowledgement` of `report.yml`. Follow "Add a template" in `templates/README.md`, and run `tests/check-templates.py`.
- Check the input for personal data such as names, phone numbers or exact GPS points before you write or map anything.
- Logos and brand colours belong to their organisations. Use the logos in `logos/`, or a file the user supplies, and only for organisations that took part in the work. Find an organisation in `logos/registry.json` by its name or acronym and write its id under `logos` in `report.yml`, as "How an agent picks a logo" in `logos/README.md` says. When the registry names a `brand_guide` for the organisation, read it in `logos/brands/` and follow its rules. Tell the user when a logo is traced, PNG only or missing.
- Draw every map in the Equal Earth projection (EPSG:8857). Keep coordinates in WGS84 for calculations and project only to draw. Check national boundaries against the official source of the country before a report is published there.
- R is the source of truth for the methods of the suite, and Python is what agents run. Use `=` for assignment in R.
- The templates keep the structure and wording of published reports, not their content. Never present a template's model sentences as findings, and replace every placeholder and generic name before delivery.
- Never take a number from the synthetic example into a real report. It describes no real trial.
- Show every reporting field of the CGIAR results framework, filled or empty, from `output/tables/reporting-fields.csv`. Suggest the Impact Areas, SDGs and innovation readiness level with the fixed rules of `docs/annual-report-standard.md`, label them as suggestions, and never suggest a principal score. SDG 17 is always suggested for tricot and maniva work. Outcome status, budget, trainee counts, innovation use and policy change come only from the programme. Trial participants are not people trained.
- Make every report machine-readable. Each figure writes the numbers it draws to `output/figure-data/`. The PDF carries them as hidden text beside the figure and, with `output/report-data.json` and the result tables, as attached files. The Word file carries them as a visible annex.
- The colophon of an annual report states that an AI assistant drafted it and which steps it did.

## Cite maniva and maniva-reports

Every report generated with this repository cites both maniva and maniva-reports, whatever its type, length or language. That holds for technical and annual reports, working papers, technical reports of the Accelerator on Digital Transformation, policy briefs, key result stories, PRMS text and any draft you hand over, rendered or not. maniva is the commons the report draws on, and maniva-reports is the standard, templates and code that produced it. Use this sentence from `template/colophon.yml` as the model. It is a guide, not a fixed text.

> This report was generated with artificial intelligence through maniva (de Sousa et al. 2026), an open commons of evidence, protocols, data and analysis for agricultural research, following the maniva-reports standard (de Sousa and Youngberg 2026).

- Write the statement in the language of the report, and adapt the wording to the report. It always says that the report was generated with AI through maniva, and cites maniva and maniva-reports in the text.
- Put both full citations of `template/colophon.yml` in the references, with their concept DOIs, in every language. Always the concept DOI, never a version DOI. maniva is https://doi.org/10.5281/zenodo.24011051 and maniva-reports is https://doi.org/10.5281/zenodo.25237044.
- Set a translated or reworded statement in `colophon.generated_by` of `report.yml`, and the renderer uses it. The colophon of an annual report, the inside cover of a working paper, the closing statement of a technical report of the Accelerator and the closing band of a policy brief carry the statement and both citations. Other types get them as a short section before the references. The R renderer adds missing references.
- A key result story or a text the user pastes elsewhere carries the statement and both citations at its end.
- Never leave out either citation. `tests/check-report.py` fails a report whose PDF or Word file lacks the maniva DOI or the maniva-reports DOI.

## Credit

Cite maniva and maniva-reports in every report as "Cite maniva and maniva-reports" above says, using `CITATION.cff` of each repository. Cite the data with the concept DOI of tricot-data (https://doi.org/10.5281/zenodo.17112491) and the methods as tricot-analysis-workflows asks. Credit the data producer of each trial by name. The report belongs to its authors. This skill gives the structure and the layout, and it does not speak for them.
