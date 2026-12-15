# Style guide

How a maniva report looks. The layout lives in `template/report.css` and the colours and fonts in a theme file under `themes/`. Change a theme, never the stylesheet, to give a report another look.

## Page

- A4 portrait. Margins of 21 mm top, 19 mm sides and 20 mm bottom.
- A footer on every page except the cover, with the report title on the left and the page number on the right.
- Body text at 9.6 pt with a line height of 1.5.

## Components

| Component | Use | Look |
|---|---|---|
| Cover | First page | Full-width band in the primary colour with a small label, the title and the subtitle. Below it the headline tiles, the authors, the institutions, the date and a status tag |
| Headline tiles | Three to five numbers on the cover | Dark tiles, the number in the accent colour, a short label below |
| Finding cards | The findings in the summary | Two columns of rounded cards, a bold sentence then the evidence. Outlined and tinted cards alternate |
| Section heading | Each section | Primary colour, with a short accent bar above |
| Subheading | Crop or topic within a section | Dark accent colour |
| Table | Exact values | Header in the primary colour with white text, tinted even rows, rounded outline. A table stays on one page |
| Figure | One message | Centred, with the caption below, a bold figure number and an accent rule at the left of the caption |
| Status tag | Draft, final | Small outlined label on the cover |
| Section label | Numbered sections of an annual report | "Section 1:" in a light weight, then the section name in bold, in the primary colour, with a thin rule under it |
| Colophon | Second page of an annual report | Citation block, licence, disclaimers and the statement on the use of AI in small type, then the acknowledgements in a tinted box |
| Fact sheet | Section 1 of an annual report | Two-column table without vertical rules, bold labels on the left |
| Year box | Year against cumulative numbers | Two columns side by side, the reporting year highlighted in the tint colour |
| Status chip | Outcome or trial-set rating given by the authors | Rounded label with a coloured dot and the word (on track, delayed, off track). Colour never carries the meaning alone |
| Definitions box | Beside any table that uses status chips | Three columns, one per status, in a tinted panel |
| Story page | Key result story | Headline across the page, standfirst in the accent colour, text in two columns, figure, and a side panel in the tint colour with the Impact Areas, scope, programmes and partners |
| Map with table | Where the trials were | Equal Earth map beside a small table of the districts with most participants |

## Theme

A theme is a YAML file with colours, fonts and chart colours, and a `source` block that names the documents it follows. `themes/cgiar.yml` is the default. Its colours and type follow the CGIAR Brand Guidelines (version 1.0, July 2025) and the CGIAR report template, which CGIAR communications shared with the team in December 2026. Their rules for CGIAR and its programmes are summarised in [`logos/brands/cgiar.md`](../logos/brands/cgiar.md). The theme is the team's application of those documents, not an official CGIAR template.

| Token | Role | cgiar theme | From the guidelines |
|---|---|---|---|
| `primary` | Headings, table headers, main series | `#033529` | Primary Green |
| `primary_dark` | Tiles, bold text | `#02211A` | Dark Green |
| `deep` | Cover band and back cover | `#033529` | Primary Green, as on the template cover |
| `highlight` | Title on the cover band | `#17F1BD` | Primary Accent Green, as on the template cover |
| `accent` | Bars above headings, numbers on tiles, caption rules | `#17F1BD` | Primary Accent Green |
| `accent_dark` | Subheadings, standfirst, status tag | `#393939` | Gray 7 |
| `tint` | Even table rows, panels | `#E2E0DF` | Primary Light, the grey highlight row of the template tables |
| `year_tint` | The reporting year in the year box | `#57FAD3` | Highlight Green |
| `ink` | Body text | `#010D09` | Primary Dark |
| `muted` | Captions, footer | `#555554` | Gray 6 |
| `rule` | Table lines and dividers | `#C6C4C3` | Gray 2 |
| `status` (on_track, delayed, off_track) | Dots of the status chips | `#88C445`, `#F1D71B`, `#EA4636` | None in the guidelines. The team's choice from the RTB Annual Technical Report 2024 |

Type follows the guidelines too. Noto Sans for text and headings and Noto Serif for the cover title and statements in the PDF, Arial in the Word file. The guidelines leave chart colours to be announced, so data figures follow the colour-blind safe rule of the suite below.

`themes/cgiar-dta.yml` is the `cgiar` theme for the CGIAR Accelerator on Digital Transformation. It adds the pink of the Digital Transformation report template (`#FF8DDF`, also the block of the Accelerator's short logo) and the accent colour the guidelines assign to Digital Transformation (`#93216D`) for the pattern, and uses Arial and Times New Roman as the Digital Transformation templates do.

`themes/blue.yml` is a second theme, for the stories layout above all. Its colours are read from the vector fills of the 2025 annual report of the Alliance of Bioversity International and CIAT, which the team supplied. Navy `#173F6E`, dark blue `#275B9B` as `primary` and the bright blue `#2893D1` as `ground`, the colour of the full-page contents. Its story colours are the blue, purple, green, orange, olive and red of that report, and its font is Barlow. Like every theme it is the team's choice of colours, not an official brand template. `ground` is optional in any theme. Without it the contents page of the stories layout takes `primary`.

To add a theme, copy `themes/cgiar.yml`, rename it, change the values and name it in `report.yml`. Check that white text on `primary` and `primary_dark`, and `accent` on `primary_dark`, keep a contrast ratio of at least 4.5 to 1.

## Cover styles

`cover_style` in `report.yml` sets the cover.

| Style | Use | Look |
|---|---|---|
| `band` | Technical reports. The default | Full-width band in the primary colour with the title, headline tiles below |
| `annual` | Annual reports | Close to the cover of the CGIAR report template. Logos on white at the top, then a deep green band with the programme label, "Annual technical report" and the year, and the title in mint. A photograph below when the authors supply one, headline tiles for the year and since the start at the foot |
| `working_paper` | Working papers, with the `cgiar-dta` theme for the Digital Transformation Accelerator | Close to the Digital Transformation version of the CGIAR report template. CGIAR logo and "Working Paper" on white with a patterned strip at the left, the title in a serif in mint on a deep green band with authors and date, and a patterned field below that holds the cover photograph. A patterned strip runs down the right edge of every text page. The back cover has the pattern, a deep green band with the CGIAR statement and the contacts, and the short logo of the Accelerator. The pattern is drawn by the renderer from the theme colours `pattern` and `pattern_mark`, never copied from the CGIAR artwork |
| `dta_technical` | Technical reports of the CGIAR Accelerator on Digital Transformation, with the `cgiar-dta` theme | After the Accelerator's draft template for technical reports (version 1). No cover page. "TECHNICAL REPORT" at the top right of every page, the first author with "et al" at the top left from page 2, the Accelerator and its web address at the foot. The first page holds the short logo of the Accelerator, the title, the authors with lettered affiliations, and an info column beside the executive summary. Numbered sections in two columns, figures and tables across both, and the Accelerator's closing statement on review, licence and the CGIAR Trust Fund with the maniva statement. Built by `script/render.py` only |
| `policy_brief` (a type, no `cover_style` needed) | Policy briefs of two pages | A maniva layout after the CGIAR Brand Guidelines and report template. Logos on white, a band in Primary Green with the title in accent green serif, the key messages in a Highlight Green panel beside one headline number in serif, numbered recommendation cards, and a closing band with the citation, licence, contacts and maniva statement. Built by `script/render.py` only |
| `stories` | Annual reports and key result stories led by photographs, with `style: stories` | A full-bleed photograph with the kicker, title, subtitle, headline tiles and date over a dark shade at the foot, and the logos on a white tab at the top. See "Stories layout" below |
| `event` | Reports made for a workshop or event. Planned, not built yet | Dark green band with partner logos at top right, a two-tone title, a black-and-white photograph when supplied, date and place in bold |

A cover photograph comes only from the authors, with its credit, and the report states the credit in the caption or the colophon. The stories layout takes its photographs from the cleared photos of tricot-workshop instead, as described below.

## Stories layout

`style: stories` in `report.yml` sets a magazine layout led by photographs, for annual reports and key result stories. Its structure follows the magazine annual reports that research centres publish. It works with any theme, and `theme: blue` gives it the blue palette. The colours come from the theme (`story_colours`, each story's text in white or ink, whichever has the higher contrast) and the font is Barlow, bundled in `template/fonts/barlow` under the SIL Open Font License. It is the team's layout and not the brand of any organisation. `reports/synthetic-example-annual/stories.yml` renders the synthetic example in it.

| Part | How the authors write it | What it becomes |
|---|---|---|
| Cover | `cover_style: stories`, `cover_photo: {photo: file.jpg}` | The photograph over the whole page, its credit at top right |
| Contents | Nothing. Every section is listed | A full page on the primary colour, a dot of the story colour beside each story, page numbers |
| Story | `## Title`, then `<!-- story: photo=file.jpg colour=2 group="Stories from the trials" -->` on the next line | A new page. The group in small capitals, the title in the story colour, a lede column with the first paragraph in bold, the photograph and the block quotes as pull quotes, and the rest of the text beside it. `<!-- end-stories -->` after the last story stops it from taking the next section |
| Story index | `<!-- story-index -->` | One card per story, in its colour, with the photograph, the first sentence and the page |
| Key numbers | `<!-- numbers -->` before a list whose items open with a bold number | Coloured blocks with the number large and its line below |
| Photo in the text | `![Description](photo:file.jpg)` | The photograph with its credit on it |

Rules for the photographs.

- They come from `assets/img/photos` of [tricot-workshop](https://github.com/AgrDataSci/tricot-workshop), named by file. The renderer finds the folder from `photos.source` in `report.yml`, the environment variable `MANIVA_PHOTOS` or a clone of tricot-workshop next to this repository.
- Only photos marked yes in the Reports column of its `CREDITS.md` are used. Photos marked no, among them every photo of Kauê de Sousa, stay in the workshop materials. The renderer stops on any other photo, on a photo without a confirmed credit, and on a photo marked small on the cover.
- Every photo carries its credit, printed on it. The renderer copies each photo into `output/photos/`, which git ignores, and lists it in `output/tables/photo-credits.csv`. `tests/check-report.py` checks that list against `CREDITS.md` and the credits against the PDF.
- A photo illustrates. It is never a result. When the people or places in a photo are not those of the trials in the report, the report says so, as the synthetic example does.
- Quotes in a story come from people who said them, with their name and role. Never write a quote for a real person.

## Logos

The logos of CGIAR, its centres and close partners are in `logos/`, recorded in `logos/registry.json` with what each file holds and where it comes from. `logos/README.md` gives the rules and the files still to request. List them under `logos` in `report.yml` by id, such as `cgiar`, or by path relative to the report folder. Any other logo comes from the authors, who put it in the report folder. A report carries a logo only for an organisation that took part in the work.

Logos sit at the foot of a `band` cover and at the top of an `annual` cover. Each sits in a box of fixed height and maximum width, 12 mm by 36 mm on a `band` cover, 15 mm by 45 mm on an `annual` cover and 18 mm by 62 mm on a `working_paper` cover, so a long wordmark does not outweigh a compact mark. A row that does not fit wraps onto a second line. The Word file uses the same box, 1.4 cm by 4.9 cm. `optical_scale` in the registry adjusts one mark by hand after looking at a layout, such as 1.35 for the tall stacked mark of Landscape Alliance. Never stretch, recolour or crop a logo.

## Charts

- Colours from the theme, which takes them from the CGIAR reports. One series in `primary`. Two opposed series, such as women and men or most and least preferred, in `primary` green and `accent` yellow, which differ in lightness and hold for colour-blind readers. Not stated or no data in `missing` grey.
- A sequence, such as a map gradient, runs from light mint to deep green (`#A9FAE7`, `#67C4AA`, `#065F4A`, `#033529`), as in the Portfolio Narrative maps.
- Categories take the muted palette of the RTB charts (`#332288`, `#117733`, `#44AA99`, `#88CCEE`, `#DDCC77`, `#CC6677`, `#882255`), which is safe for colour-blind readers. Never a green and red pair for two opposed series.
- Year against cumulative. The reporting year in `primary`, earlier years in mint (`single_light`).
- One axis per chart. Two measures of different scale go in two panels.
- Thin marks, light grid, axis text in grey. Values that matter are labelled on the chart.
- Estimates carry their interval. Grey marks a trial where the entries do not differ.
- Entries on the vertical axis, ordered from most to least preferred, so names read without rotation.
- Text in charts is black or grey, never the series colour.
- Width of 16 cm for a full-width figure at 300 dpi. Panels side by side for trials of the same crop.

## Maps

Every map uses the Equal Earth projection (EPSG:8857). Coordinates stay in WGS84 for calculations and are projected only to draw. Site points come from coordinates rounded to two decimals, and a map says so when it matters.

Crop the map to the region of the trials. Boundaries shown on a map are indicative. Before a report is published in or for a country, check the boundaries against the official source of that country and replace the boundary file if needed. `report.yml` takes the path of a boundary file under `boundaries`.

## Word version

Every report comes as a PDF and as a Word file. The PDF shows the layout and carries the machine-readable data, hidden beside each figure and attached as files. The Word file is for comments and edits, ends with an annex of the data behind the figures, with tracked changes, by partners who do not use the repository. It holds the same text, tables and figures, takes its styles from `template/reference.docx` and uses Arial, so it opens the same everywhere. Layout that Word cannot hold, such as two columns or the story side panel, becomes plain text and lists. Rebuild `template/reference.docx` with `python3 template/make-reference-docx.py cgiar` after a change to the theme. Edits made in Word go back into `content/report.md` before the next render.

## Typography

Inter for text and Inter Display for titles, with a system sans-serif as fallback. Both are open fonts. A theme can name other fonts that are installed on the machine that renders the report.
