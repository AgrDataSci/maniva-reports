<!-- badges: start -->
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25237044.svg)](https://doi.org/10.5281/zenodo.25237044)
[![ProjStatus](https://www.repostatus.org/badges/latest/wip.svg)](https://www.repostatus.org/#wip)
[![Lifecycle](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/AgrDataSci/maniva-reports/blob/main/LICENSE)
<!-- badges: end -->

<a href="https://github.com/AgrDataSci/maniva"><img src="docs/maniva-logo.svg" alt="Part of maniva" height="64" align="right"></a>

# maniva-reports

*AI-assisted reproducible reports from research data*

> Kauê de Sousa, Brayden Youngberg

Standards, templates, layouts and code that let an AI assistant, or you, turn research data into a report people want to read. Any data with results go in, such as on-farm trials in the [tricot-data](https://github.com/AgrDataSci/tricot-data) format, climate data or a programme's own result lists. A PDF with a cover, key findings, figures and a data statement comes out, in CGIAR formats and ready for CGSpace, PRMS or a donor, with a Word version of the same report for comments and edits. It serves CGIAR Centers, Science Programs and Accelerators and their partners, and every number traces to a file written by code.

This repository belongs to the analysis layer of [maniva](https://github.com/AgrDataSci/maniva). The methods come from [tricot-analysis-workflows](https://github.com/AgrDataSci/tricot-analysis-workflows) and the data from [tricot-data](https://github.com/AgrDataSci/tricot-data). This repository adds how to tell the story and how to lay it out. [ClimMob-analysis](https://github.com/AgrDataSci/ClimMob-analysis) keeps producing the standard report of a ClimMob project. maniva-reports serves data that are already in the commons, across trials, seasons and programmes.

## Use it

You need no installation and no code.

1. Copy the maniva link.
   ```text
   https://github.com/AgrDataSci/maniva
   ```
2. Paste it into Claude or ChatGPT, on the website or the phone app. These are the assistants we test maniva with. Gemini and Copilot give weaker answers for now, and others such as DeepSeek are untested. If you try one, [tell us how it went](https://forms.gle/iJqjqCWhWVify6mH6).
3. Ask your question in your own words, for example "Make a technical report of the 2024 bean trials in Tanzania."

The assistant runs the analysis and writes the report as a PDF to read and a Word file to edit, with every number traced to the data. Where it cannot build the files, it says so and gives you the text and tables. To keep the answer to reports, paste this repository's link instead, `https://github.com/AgrDataSci/maniva-reports`. The [glossary](https://github.com/AgrDataSci/maniva/blob/main/GLOSSARY.md) explains words such as PRMS and CGSpace.

**AI assistants.** Read [`AGENTS.md`](AGENTS.md), then [`SKILL.md`](SKILL.md).

## Who it is for

| User | Decision it improves | Where you see it |
|---|---|---|
| National partners and programme teams who ran the trials, and the scientists and data managers who support them | Which entries to test again, multiply or release, and what to report to funders | Reports published on CGSpace and in PRMS that cite the data |
| Partners deciding whether to publish their trial data | Whether sharing data in maniva is worth the effort | New trial sets contributed to tricot-data |

## Report types

| Type | For | Template |
|---|---|---|
| Technical report | Results of a set of trials, for partners and CGSpace | [templates/technical-report/](templates/technical-report/) |
| Annual report | One year of a programme and its record since the start, in the seven sections of the CGIAR annual technical report, with candidate results for PRMS and a key result story | [templates/annual-report/](templates/annual-report/) |
| Working paper | One point argued from evidence, for colleagues and partners | [templates/working-paper/](templates/working-paper/) |
| Technical report of the CGIAR Accelerator on Digital Transformation | One piece of work of the Accelerator, in the layout of its technical report template | [templates/dta-technical-report/](templates/dta-technical-report/) |
| Policy brief | One message from the evidence for decision makers, in two pages | [templates/policy-brief/](templates/policy-brief/) |
| Key result story | One result on one or two pages | Section 7 of the annual report |

How CGIAR reports are built, and which parts maniva fills from the data, is in [docs/cgiar-reporting.md](docs/cgiar-reporting.md).

## Templates

This repository holds the rules and the inputs to produce reports, and no report. Each template keeps the structure, section order, figure set and model wording of a published report, with all its data taken out, and credits the report it comes from by its handle or DOI. Your own report is built in your copy and stays with you and your team until you publish it. See [templates/README.md](templates/README.md).

One synthetic test case checks the code. It runs on an invented programme in `tests/fixtures/`, drawn from a model with known answers, and `tests/check-synthetic.py` and `tests/test-synthetic.R` compare its result tables with those answers. Run it to see every output of an annual report, see [tests/synthetic-example-annual/](tests/synthetic-example-annual/).

---

*The rest of this page is for people who work with the files and code directly.*

## How it works

1. **Choose the trials.** By trial id, or by country, crop, year and programme, in `report.yml`.
2. **Run the analysis.** The R scripts read the trials from their source and write one result table per section, using the methods of tricot-analysis-workflows.
3. **Write the text.** A person or an AI assistant writes `content/report.md` from the result tables, following the report standard.
4. **Render.** The renderer adds the cover, the finding cards, the figures and the theme, and writes a PDF to read and a Word file to comment on and edit.

```
Rscript script/01-analysis.R reports/<folder>
Rscript script/02-figures.R  reports/<folder>
Rscript script/03-render.R   reports/<folder>
```

Without R, the analysis runs in Python with the maniva ports and the checked translations of tricot-analysis-workflows, and `python3 script/render.py reports/<folder>` renders the PDF and the Word file. AI assistants work this way by default, since most cannot run R.

With an AI assistant, start from [maniva](https://github.com/AgrDataSci/maniva) and ask for a report of your trials. The maniva router sends every report request here, and the assistant follows [SKILL.md](SKILL.md).

## What is in the repository

| Path | Content |
|---|---|
| [SKILL.md](SKILL.md) | Procedure for AI assistants |
| [AGENTS.md](AGENTS.md) | Rules for AI agents |
| [docs/report-standard.md](docs/report-standard.md) | Sections, what each must show, method defaults, wording and checks |
| [docs/annual-report-standard.md](docs/annual-report-standard.md) | Sections and checks of the annual report and the key result story |
| [docs/cgiar-reporting.md](docs/cgiar-reporting.md) | How CGIAR annual reports are built and what maniva fills from data |
| [docs/style-guide.md](docs/style-guide.md) | Page layout, themes, charts and maps |
| [themes/](themes/) | Colours and fonts, one file per theme |
| [logos/](logos/) | Logos of CGIAR, its centres and partners, with their sources and rules |
| [template/report.css](template/report.css) | The page layout of the PDF |
| [template/reference.docx](template/reference.docx) | The styles of the Word version |
| [script/](script/) | R workflow, three numbered scripts and their helpers, and `render.py`, the Python mirror of the renderer |
| [templates/](templates/) | Start a new report from here. A blank skeleton and one template per report type, with no data |
| [reports/](reports/) | Your working folder. Git ignores everything in it, so no report enters this repository |
| [tests/](tests/) | The synthetic test case with known answers, and the checks, including `check-templates.py`, which keeps reports out of this repository |
| [.github/workflows/check-synthetic.yml](.github/workflows/check-synthetic.yml) | Runs the checks on GitHub, on demand for now |
| [.github/workflows/check-templates.yml](.github/workflows/check-templates.yml) | Checks on every pull request that the repository holds templates and no report |

Each report folder follows the layout of [template-repo-data-analysis](https://github.com/AgrDataSci/template-repo-data-analysis), with `content/`, `output/`, `decisions/` and `metadata/`.

## Status

Under construction.

- The report standard, the style guide, the themes and the layouts are in use. The themes follow the CGIAR Brand Guidelines and report templates, summarised in `logos/brands/cgiar.md`.
- The working paper, the technical report of the Accelerator on Digital Transformation and the policy brief are built by `script/render.py` only, not by the R renderer yet.
- The R scripts are written and **not executed yet**. They mirror the Python drafts that produced the first reports where R was not available. The annual draft is kept in the synthetic test case under `tests/synthetic-example-annual/script/other-language/`.
- The Python draft passes every check on the synthetic example. It was written before the Python ports of maniva existed. New drafts use pyPlackettLuce, pygosset and pyclimatrends.
- `script/render.py` renders any report folder without R. It is the newest of the per-report renderers, from the environment-data working paper, and renders the synthetic example so that `tests/check-report.py` passes.

Planned next.

- Rewrite the Python drafts with the ports and check them against the R outputs, as the use cases of tricot-analysis-workflows do with `tests/test_python_parity.py`.
- Run the R scripts on the synthetic example until `tests/test-synthetic.R` passes, then switch the GitHub check on for every pull request.
- A GitHub Action that renders a report for a trial id, so partners get a report without installing R.
- Themes for partner organisations.
- Sections for climate and environment, with the environment-data layer.

## Standards

- Write maniva and tricot in lowercase, always. tricot stands for triadic comparison of technology options.
- R is the source of truth for methods, with `=` for assignment. AI assistants run Python by default.
- Every map uses the Equal Earth projection (EPSG:8857).
- Colours come from CGIAR reports, in `themes/cgiar.yml`. Logos of CGIAR and its centres are in `logos/`.
- Trial data are read from their source and never copied into a report folder. No report enters this repository. A published report comes back only as a template, without its data and with its handle or DOI.

## Guidance, not prescription

The report standard records how the team writes reports. Authors adapt it to their reader and their data. A report presents evidence from the data it names. It does not establish adoption, market share or causal effects.

## Authors

- Kauê de Sousa, Bioversity International
- Brayden Youngberg, Bioversity International

## Citation and license

maniva-reports is the reporting layer of [maniva](https://github.com/AgrDataSci/maniva), an open commons for agricultural research. Cite both whenever you use this repository, and every report generated with it cites both (see "Cite maniva and maniva-reports" in [SKILL.md](SKILL.md)).

> de Sousa K, Youngberg B. 2026. maniva-reports. AI-assisted reproducible reports from research data. Version 0.1.0. Zenodo. https://doi.org/10.5281/zenodo.25237044
>
> de Sousa K, Laporte M-A, Youngberg B, Cremaschi A, Chase R, Rouard M, Guignon V, van Etten J. 2026. maniva. An open commons for agricultural research. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.24011051

The DOI of maniva-reports is the concept DOI, which always resolves to the latest version. To cite one release exactly, use its version DOI from the Zenodo record. The same citations are in [CITATION.cff](CITATION.cff) and, for LaTeX and reference managers, in [CITATION.bib](CITATION.bib).

```bibtex
@software{desousa_maniva_reports_2026,
  author    = {de Sousa, Kauê and Youngberg, Brayden},
  title     = {maniva-reports. AI-assisted reproducible reports from research data},
  year      = {2026},
  version   = {0.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25237044},
  url       = {https://doi.org/10.5281/zenodo.25237044}
}

@software{desousa_maniva_2026,
  author    = {de Sousa, Kauê and Laporte, Marie-Angélique and Youngberg, Brayden and Cremaschi, Almendra and Chase, Rachel and Rouard, Mathieu and Guignon, Valentin and van Etten, Jacob},
  title     = {maniva. An open commons for agricultural research},
  year      = {2026},
  version   = {1.0.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24011051},
  url       = {https://doi.org/10.5281/zenodo.24011051}
}
```

Code and documentation are released under the [MIT License](LICENSE), copyright International Plant Genetic Resources Institute (Bioversity International). Each report belongs to its authors and states its own citation. The trial data keep their licence, CC0 1.0 for tricot-data. The logos in [logos/](logos/) belong to their organisations and are not covered by this licence. The Barlow fonts in `template/fonts/` are under the SIL Open Font License.

