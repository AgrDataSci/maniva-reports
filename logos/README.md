# Logos

Logos the team can place on a report, one name per organisation in lowercase with hyphens, and a suffix for each variant. Most are cut from publications the team supplied, so the marks are the ones CGIAR and its centres used in 2025 and 2026. Others were supplied by the team as files. None is redrawn, recoloured or stretched.

| File | Mark | Use on | Source |
|---|---|---|---|
| `cgiar.svg`, `cgiar.png` | CGIAR with the tagline "Science for a food-secure future" | White pages | CGIAR Portfolio Narrative 2025, cover |
| `cgiar-no-tagline.svg`, `.png` | CGIAR without the tagline | White pages, small sizes | Same |
| `cgiar-white.png` | CGIAR, white | Dark covers and bands | Name tag of the Opportunity Crops India Workshop, 2026 |
| `alliance-bioversity-ciat.svg`, `.png` | Alliance of Bioversity International and CIAT | White pages | CGIAR Portfolio Narrative 2025, back cover |
| `alliance-bioversity-ciat-white.png` | Same, white | Dark covers and bands | Name tag, 2026 |
| `crop-trust.svg`, `.pdf`, `.png` | Crop Trust, horizontal positive, in colour | White pages, reports on work the Crop Trust funds or leads, such as BOLD | High-resolution horizontal positive logo supplied by the team, December 2026 |
| `crop-trust-white.svg`, `.pdf`, `.png` | Crop Trust, horizontal negative, white | Dark covers and bands | High-resolution horizontal negative logo supplied by the team, December 2026, replacing the name-tag cut |
| `africarice`, `cifor`, `cimmyt`, `cip`, `icarda`, `icrisat`, `ifpri`, `iita`, `ilri`, `irri`, `iwmi`, `world-agroforestry`, `worldfish` | CGIAR centres, current marks. `cimmyt` is the latest CIMMYT logo | White pages | CGIAR Portfolio Narrative 2025, back cover |
| `cimmyt-previous` | CIMMYT, earlier mark with the full name in one line | White or light pages, only where the earlier mark is asked for | Vector file supplied by the team, 2026 |
| `cip-without-tagline` | CIP with "International Potato Center" and no CGIAR line, transparent background | Any light background | Vector file supplied by the team, 2026 |
| `icar` | Indian Council of Agricultural Research | Reports with ICAR partners | Vector file supplied by the team, 2026 |
| `cgiar-digital-transformation` | CGIAR Digital Transformation, which maniva is developed under | Reports and material produced through maniva | Traced from a PNG supplied by the team, 2026 |
| `pabra` | Pan-Africa Bean Research Alliance | PABRA reports | Traced from a PNG supplied by the team, 2026 |
| `pabra-30-years` | PABRA with the badge of its 30 years | PABRA material of the anniversary | Traced from a PNG supplied by the team, 2026 |
| `worldveg.png` | World Vegetable Center, round mark with "WorldVeg" | White pages, reports with WorldVeg as data producer or partner | PNG supplied by the team, December 2026, white margin trimmed. 180 pixels high, so keep it small until WorldVeg sends a vector file |
| `iica.png` | Inter-American Institute for Cooperation on Agriculture (IICA), wordmark with the seal, transparent background | Any light background, reports with IICA as partner | PNG supplied by the team, December 2026, transparent margin trimmed |
| `iniap.png` | Instituto Nacional de Investigaciones Agropecuarias (INIAP), with the Gobierno del Ecuador mark as supplied | White pages, reports with INIAP as data producer or partner | PNG supplied by the team, December 2026, white margin trimmed |
| `nmbu.png` | Norwegian University of Life Sciences (NMBU), mark with the full name | White pages, reports with NMBU as partner | PNG supplied by the team, December 2026, white margin trimmed |
| `norway.png` | Norway, the flag mark with "Norway", the funder mark of the Norwegian government, transparent background | Any light background, reports on work Norway funds, directly or through Norad or the Crop Trust | PNG supplied by the team, December 2026, transparent margin trimmed |

Every mark comes in three files. SVG is the vector the PDF renderer uses. PDF is the same vector for other tools, such as Word, PowerPoint or InDesign. PNG is 400 pixels high and goes in the Word version of a report. White variants exist only as PNG, with a transparent background, except `crop-trust-white`, which also comes as a vector.

`worldveg`, `norway`, `iica`, `iniap` and `nmbu` exist only as PNG until their organisations send vector files. The PDF renderer takes a PNG path in `report.yml` as it takes an SVG.

Traced logos were turned from pixels into vector shapes by colour, so they scale but lose fine detail. Replace them with the official vector file when the organisation sends one.

## How to use them

List the files under `logos` in `report.yml`, with paths relative to the report folder, for example `../../logos/cgiar.svg`. The renderer places them at equal height in one row on the cover. Use the white variants only on a dark background.

## Rules

- Use the logo of an organisation only on a report that organisation took part in, and only with the rights its people grant. CGIAR and each centre publish brand guidelines, and those govern.
- Never redraw, recolour, crop or stretch a logo. Add a missing logo only from a file the organisation or the authors supply.
- The Alliance of Bioversity International and CIAT is changing its name at the end of November 2026. Replace its logo here once the new mark is out, and keep the legal name, Bioversity International or CIAT, in the text of a report.
- These marks belong to their organisations. They are not covered by the licence of this repository.
