# maniva-reports (development)

- University of Inland Norway (INN), Universitetet i Innlandet, joins the logo library with its Norwegian logos, the green horizontal main logo (`inn`), a black one (`inn-black`) and their stacked versions (`inn-vertical`, `inn-vertical-black`). PNG from the press logo page of the university, supplied by the team. The vector files and a white logo for dark covers are listed as files to request. English text names it University of Inland Norway.

- Python by default for agents (11 Dec 2026). Steps 5 and 7 of `SKILL.md` and `AGENTS.md` send assistants to Python for the analysis and the rendering, and to R only when R is already installed or the user asks for it. `script/render.py` is the Python mirror of `script/03-render.R`, promoted from the renderer of the environment-data working paper, the newest of the per-report copies. It renders the synthetic example, and `tests/check-report.py` passes. The per-report copies stay in their folders as the record of how those reports were made.

- New analysis level `python-checked`, decided by Kauê de Sousa on 11 December 2026. A report whose analysis ran in Python with the maniva ports and the Python translations of tricot-analysis-workflows, after every one matched reference values computed in R, can leave draft once the authors approve it, as an `r-workflow` report does. The analyst sets it in `report.yml` with `parity_check`, the path of the reference check CSV, and `tests/check-report.py` fails the report unless every row of that CSV passes. Agents such as Claude and ChatGPT mostly cannot run R, so without this level a checked Python analysis could never be final. The R scripts stay the source of truth. First used by the environment-data working paper.

- Python drafts use the maniva ports. When R cannot run, step 5 of `SKILL.md` sends the analysis to pyPlackettLuce, pygosset and pyclimatrends, and to the Python translation of a tricot-analysis-workflows use case where one exists, after its parity test. The report stays a draft until the R scripts run, and names the port versions.

- Stories layout. `style: stories` in `report.yml` sets a magazine layout led by photographs, for annual reports and key result stories. A full-bleed photo cover, a full-page contents on the theme colour, an index of story cards with their pages, story pages with a lede column, pull quotes and photos, blocks of key numbers and photos in the text. Markers in the markdown, described in `docs/style-guide.md`, so the same content renders in the standard layout. The structure follows the magazine annual reports of research centres. Colours come from `story_colours` in the theme, and the font is Barlow, bundled with its licence in `template/fonts/barlow`.
- `blue` theme, with colours read from the 2025 annual report of the Alliance of Bioversity International and CIAT that the team supplied. A team's choice of colours, not a brand template. An optional `ground` colour sets the contents page of the stories layout.
- Photos for the stories layout come from tricot-workshop, only those marked yes under Reports in its `CREDITS.md`. The photos of Kauê de Sousa are marked no and stay in the workshop materials. The renderer stops on any other photo, prints the credit on every photo and writes `output/tables/photo-credits.csv`. `tests/check-report.py` checks the list and the printed credits.
- `script/helper/stories.py` for the Python renderers, tested on the synthetic example (`stories.yml`). `script/helper/stories.R` mirrors it in the R renderer, not executed yet. `script/03-render.R` and `render_report()` take an optional settings file, and the R renderer reads `content` from it.

- Data quality reviews. `docs/report-standard.md` gains a section on reports that assess the quality of the data. Each issue is stated with its reach and its explanation, no verdict tables, suggestions that lead by influence, results only, and the limitations stay. The method is `decisions/data-quality.md` in tricot-analysis-workflows.
- Method defaults for zero weights and lost plots, for selecting harvest rows by trait and observer, and for weather indices from the planting date of each farm with climatrends. A draft computed outside R names every index or threshold that is not the documented one.
- Files derived per participant or per farm, such as per-farm weather series or pseudonymous submitter codes, stay outside the report folder. `AGENTS.md`, `SKILL.md` and the delivery checklist say so.

- Logo registry. `logos/registry.json`, with its schema, records 25 organisations, 31 variants and 79 files, each with what the file really holds (vector, extracted, traced, PNG only or an image inside an SVG), its source, background, shape and status. `tests/check-logos.py` checks the registry against the files, rejects SVGs that carry scripts or external links, and draws a contact sheet. It runs in the `check-logos` workflow on every change to `logos/`.
- The audit found that `icrisat.svg` and `icrisat.pdf` wrap a 321-pixel image, and that the white CGIAR and Alliance PNGs are 203 and 244 pixels high. The README said every PNG was 400. Both are now recorded, and listed with the other files to request.
- CIFOR and World Agroforestry are marked historical, now Landscape Alliance (June 2026). Landscape Alliance added from files the team supplied, a positive stacked mark (`landscape-alliance`, 459-pixel PNG from a JPEG) and a negative horizontal mark (`landscape-alliance-white`). Both are raster until a vector file arrives. The README line on the change of name of the Alliance of Bioversity International and CIAT is removed.
- Logos in `report.yml` take registry ids, such as `cgiar` or `{institution: cimmyt, variant: cimmyt-previous}`, as well as paths, which keep working. Each logo sits in a box of fixed height and maximum width, and a long row wraps, in the R and Python renderers and in Word. Six logos on an annual cover used to run off the page.

- Every report cites maniva, whatever its type, length or language. The statement of `template/colophon.yml` now opens with "This report was generated with artificial intelligence through maniva (de Sousa et al. 2026), an open commons of evidence, protocols, data and analysis for agricultural research, following the maniva-reports standard." The sentence is a model. Agents write it in the language of the report and may adapt the wording, as long as it says the report was generated with AI through maniva and cites it. A new "Cite maniva" section in `SKILL.md`, and `AGENTS.md`, the report standards and the templates say so.
- The R renderer adds the statement as a section before the references in technical reports, keeps it in the colophon of annual reports, and adds the maniva reference to every reference list that lacks it (`cite_maniva()`). A translated or reworded statement goes in `colophon.generated_by`, which the R and Python renderers use (`read_colophon()`).
- `tests/check-report.py` fails a report whose PDF or Word file lacks the maniva DOI, and notes when the English statement is absent so the agent checks the translation.
- The India, Tanzania and synthetic examples re-rendered with the new statement. The India technical report gains the section and the reference in `content/report.md`.

- New logos for partners of the BOLD work in Ecuador, IICA, INIAP and NMBU, and the Crop Trust in colour (`crop-trust`). `crop-trust-white` now comes from the high-resolution horizontal negative logo, as SVG, PDF and PNG.
- A request for an analysis, not a report, goes to tricot-analysis-workflows, which delivers a zipped project in the template-repo-data-analysis layout. `SKILL.md` and `AGENTS.md` say so in one line each, so an agent that loads this skill directly still hands over.
- `tests/check-report.py` packs the report folder into `output/<folder>.zip` and lists it with the PDF and the Word file, so the folder reaches the user as one file. Step 9 of `SKILL.md` delivered the folder before, but the check did not list it. Point to the folder instead when the user works in a clone of this repository. Zips are ignored by git.

# maniva-reports 0.2.0 (2026-11-23)

- Page numbers in the contents of every report type. Chrome has no `target-counter()`, so the renderers print twice. The Python renderer reads the named destinations of the first print, the R renderer finds each heading in the page text with pdftools. Contents entries link to their sections. Headings with a page break before them are now listed too.
- Annual report type after the CGIAR annual technical report, in `docs/annual-report-standard.md`, with the CGIAR formats described in `docs/cgiar-reporting.md`. Seven numbered sections, colophon with a statement on the use of AI, fact sheet, year against cumulative, status chips, PRMS result candidates and a key result story page.
- Cover styles `band`, `annual` and `event`. Layout components in `template/report.css`, annual skeleton in `reports/_template/content/annual-report.md`.
- R workflow extended for the annual type (`script/helper/annual.R`, figures and renderer), not executed yet.
- Colours of the `cgiar` theme and of the charts taken from the CGIAR Portfolio Narrative 2025 and the RTB Breeding Annual Technical Report 2024.
- Logos of CGIAR, its centres, the Alliance of Bioversity International and CIAT and the Crop Trust in `logos/`, as SVG and PNG.
- Every report also comes as a Word file for comments and edits, styled by `template/reference.docx`.
- Annual cover after the Portfolio Narrative, with logos, a deep green band and the title in mint.
- Reporting fields of the CGIAR results framework, all printed, with Impact Areas, SDGs (always SDG 17) and readiness level suggested from the data by fixed rules (`reporting-fields.csv`).
- Machine-readable reports. The data of each figure in `output/figure-data/`, hidden in the PDF text layer and attached to the PDF with the result tables and `report-data.json`, and printed as an annex in the Word file.
- Core plus data modules (`docs/inputs.md`). Besides tricot trials, any programme can report from a list of results (`inputs/results.csv`) or form exports, with its context, and the analysis stays descriptive. Tag rules for text inputs are conservative and keep the matched words.
- Private reports live in `reports/private/`, ignored by git. Renderer scripts find the repository root at any depth.
- Colophon texts that depend on the data (data licence, evidence, acknowledgements, map note) can be set in `report.yml`. A story can carry its own tag suggestions. The cumulative tile group is dropped when a report has none.
- Preflight and delivery checks, after the feedback of a session with another assistant on 23 November 2026. `tests/preflight.py` sets the analysis level (`r-workflow`, `draft`, `descriptive`) from the installed tools, checks the trial fields the workflow reads and lists quality flags. `tests/check-report.py` checks the deliverables and lists the files to offer. The colophon states the analysis level, and a report not computed with the R workflow keeps a draft status on its cover. `script/01-analysis.R` records the level when it runs.
- Trial dates fall back to `datasets.csv` (day/month/year) and then to the plot moments, since 34 files of the November 2026 release have no `metadata.date`. Fixed the `start_year` filter of `read_trials()`, which read the day instead of the year. Python figure scripts set a writable matplotlib folder.
- Working paper type (`type: working_paper`, `cover_style: working_paper`) and the `cgiar-dta` theme, after the DTA working paper of October 2026. Inside cover with authors and roles, the unit text, citation and AI statement, contents with subsections, a patterned strip on every text page drawn in the page margin boxes, and a back cover with the CGIAR statement and contacts. Built in the Python renderer only. The synthetic example also renders as a working paper (`working-paper.yml`).
- The renderer takes another settings file as a second argument and another content file through `content` in the settings.
- India and Tanzania marked as worked examples of the standard on open data, not reports of the programmes, with the teams' agreement to keep them public.
- Synthetic example programme in `tests/fixtures/` with known answers, the synthetic annual report `reports/synthetic-example-annual/`, the checks `tests/check-synthetic.py` (passing on the Python draft) and `tests/test-synthetic.R`, and a manual GitHub workflow.
- Colophon states that the report was generated with AI through maniva, a CGIAR Digital Transformation Accelerator commons, and cites maniva (`template/colophon.yml`).
- The maniva router sends every report request to this repository (maniva PR #45). The colophon cites maniva with its current authors, including Mathieu Rouard and Valentin Guignon.
- Test annual report on the PABRA bean trials in Tanzania, 2024 with the record since 2021, from a Python run.

# maniva-reports 0.1.0 (2026-11-19)

First content, on branch `claude-kauedesousa`.

- Report standard and style guide in `docs/`.
- `cgiar` theme and page layout in `themes/` and `template/`.
- R workflow in `script/`, not executed yet.
- Report template in `reports/_template/`.
- First report, the 2025 tricot trials of the ICAR-Bioversity Annual Workplan in India, as a draft built from a Python run.
