# CGIAR brand rules

Rules for the name, logo, colours and type of CGIAR and its Science Programs and Accelerators on a maniva report. They summarise the CGIAR Brand Guidelines, version 1.0 (July 2025), and the report templates of CGIAR communications (the CGIAR report template, its Digital Transformation version and the draft template for technical reports of the CGIAR Accelerator on Digital Transformation, version 1), which the team received from CGIAR communications in December 2026. The guidelines and templates themselves are not stored here. Ask CGIAR communications for the current copy.

Read this file before you put a CGIAR logo on a report, or a logo of a Science Program or Accelerator. `logos/registry.json` points here through `brand_guide`.

## The name

- Write CGIAR, never "the CGIAR". It is a name, not an acronym, and is not spelled out.
- Never shorten it to "the CG" in writing.
- A one-sentence description that follows the guidelines is "CGIAR is the world's largest publicly funded agrifood research partnership". Use the current figures of CGIAR communications for staff, Centers and partners, never figures from memory.

## The logo

| Variant | Use |
|---|---|
| `cgiar` | The main logo, wheat symbol and CGIAR wordmark in green boxes, with the tagline "Science for a food-secure future". Light backgrounds |
| `cgiar-no-tagline` | The same logo without the tagline. Required next to a Science Program, and on websites |
| `cgiar-white` | The inverted logo. Dark backgrounds only, and sparingly |
| `cgiar-<programme>` | The short logo of a Science Program or Accelerator, the CGIAR logo followed by a block in the colour of the programme |

- The logo always sits in its box. Never use the symbol or the wordmark without the box.
- Keep clear space around the box at least the height of the "C" of the wordmark.
- Never smaller than 10 mm high in print or 40 pixels on screen. Below that, CGIAR uses a favicon, which is not in this library.
- The tagline never appears on a website or next to a Science Program.
- Never recolour, outline, crop, stretch, tilt or mirror the logo. Only the brand green and the inverted version exist.
- Never place the logo over a pattern, and never over a photograph without its box. The logo needs enough contrast with its background.
- **Never show two CGIAR logos together.** A short logo of a Science Program already holds the CGIAR logo, so a cover with `cgiar-digital-transformation` does not also carry `cgiar`.
- Never make a logo for a programme that has none. A programme without a file in this library goes unnamed on the cover and named in the text.

## Science Programs and Accelerators

A programme appears next to CGIAR through the block system. The programme name sits in a block of the height of the CGIAR logo, in the colour of the programme, after the full CGIAR logo. Several programmes are added as further blocks with the same gap, wrapping to a second line when needed. The library holds the short logo of each programme as supplied. Do not assemble blocks yourself.

Each programme has a primary colour, the colour of its block, and an accent colour, to use alongside the CGIAR palette.

| Programme | Logo id | Primary | Accent |
|---|---|---|---|
| Better Diets and Nutrition | `cgiar-better-diets-nutrition` | `#D0B58D` | `#79634B` |
| Breeding for Tomorrow | `cgiar-breeding-for-tomorrow` | `#F37E91` | `#CA3043` |
| Capacity Sharing | `cgiar-capacity-sharing` | `#9F99CB` | `#2F2E81` |
| Climate Action | `cgiar-climate-action` | `#71A3D7` | `#1955A6` |
| Digital Transformation | `cgiar-digital-transformation` | `#E492BE` | `#93216D` |
| Food Frontiers and Security | `cgiar-food-frontiers-security` | `#6CCDE7` | `#0C7280` |
| Gender Equality and Inclusion | `cgiar-gender-equality-inclusion` | `#F8995D` | `#DB3D3F` |
| Genebanks | `cgiar-genebanks` | `#ABD693` | `#5E874C` |
| Multifunctional Landscapes | `cgiar-multifunctional-landscapes` | `#66C291` | `#164D2F` |
| Policy Innovations | `cgiar-policy-innovations` | `#FDEA87` | `#CD9E33` |
| Scaling for Impact | `cgiar-scaling-for-impact` | `#D685FF` | `#733A96` |
| Sustainable Animal and Aquatic Foods | `cgiar-sustainable-animal-aquatic-foods` | `#FFD253` | `#E56C47` |
| Sustainable Farming | `cgiar-sustainable-farming` | `#A79F7C` | `#494C32` |

The block colours in the logo files differ slightly from these values for some programmes, such as the pink of Digital Transformation (`#FF8DDF` in the files and in the Digital Transformation report template). The files are used as supplied.

## Colours

For screen and Word, from the RGB set of the guidelines. The CMYK set is for professional print only.

| Role | Name | Hex |
|---|---|---|
| Primary | Primary Green | `#033529` |
| Primary | Primary Accent Green | `#17F1BD` |
| Primary | Primary Dark | `#010D09` |
| Primary | Primary Light | `#E2E0DF` |
| Complementary | Dark Green | `#02211A` |
| Complementary | Lighter Green | `#065F4A` |
| Complementary | Highlight Green | `#57FAD3` |
| Greys | Gray 1 to 8 | `#E2E0DF`, `#C6C4C3`, `#AAA8A7`, `#8E8C8C`, `#727070`, `#555554`, `#393939`, `#1D1D1D` |

The guidelines leave chart colours to be announced. Data figures in maniva follow the colour-blind safe rule of the suite (Dark2 by role, Okabe-Ito for four or more categories), and the CGIAR colours frame the page.

## Type

- **Publications.** Noto Sans, bold for titles and headings, regular for body text and sub-headers, light only for footnotes, sources, the body intro and captions. Noto Serif for large statements, figures set as statements and pull quotes. Both are open Google fonts.
- **Word and PowerPoint.** Arial, bold for titles and headings, regular for body text. Times New Roman for statements and pull quotes.
- The report templates set the styles in Word as follows. Title Arial bold 22, subtitle Arial 18, heading 1 Arial bold 14 in sentence case, heading 2 Arial 12, body intro Arial 11, body text Arial 9, sources Arial 7, statements Times New Roman 40, caption and source footnotes Times New Roman 7.

## Report templates

- **CGIAR report template.** A cover with the CGIAR logo at the top left on white, the title in accent green on a Primary Green band with the date and a description, and a photograph framed by a pattern. Then contents, text pages with a pattern strip, tables with a Primary Green header row, an accent green subheading row, a grey highlight row and a total row, and a back page with a photograph framed by the pattern, a Primary Green band with the title and text, and the logo, or the logo with programme blocks.
- **Digital Transformation report.** The same template with the pattern in the pink of the Digital Transformation block.
- **Technical report of the Accelerator on Digital Transformation, draft version 1.** "TECHNICAL REPORT" and "CGIAR Accelerator on Digital Transformation" with its web address in the header and footer of every page, the short logo of the Accelerator at the top left, a long title, authors with lettered affiliations, an info column (date submitted, keywords, area of work) beside the executive summary, numbered sections in two columns, and a closing statement. That statement says the publication is an output of the Accelerator, has not been independently peer reviewed, is licensed CC BY 4.0 in line with the CGIAR Open and FAIR Data Assets Policy, that CGIAR holds the copyright, and thanks the funders of the CGIAR Trust Fund. Use the wording of the template, adapted to the report.

## Images and patterns

- Images support the text and are not the means of recognition. Show people in meaningful contexts, across regions, with gender balance.
- Never put text directly on a photograph, never show children in work settings, and never reinforce stereotypes, such as only women cooking.
- The patterns of CGIAR (Water, Satellite, Rice) use Primary Green with Highlight Green for the core brand, or the colours of a programme. As a border a pattern is 10 mm wide. maniva draws its own pattern in these colours. It does not copy the CGIAR artwork.
