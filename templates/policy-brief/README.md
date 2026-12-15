# Policy brief template

A policy brief puts one message from the evidence in front of decision makers in two pages. CGIAR has no template for policy briefs, so this is a maniva layout that follows the CGIAR Brand Guidelines and the CGIAR report template. It is not an official CGIAR format.

The first page holds the logos on white, a dark green band with the title and one sentence on who should act, the key messages in a highlight panel beside one headline number set large in serif, and the challenge. The second page holds the evidence with one figure, a short note on its limitations, numbered recommendations as cards, the sources under "Read more", and a closing band with the citation, the licence, the contacts and the maniva statement.

**Source.** A maniva template, following the CGIAR Brand Guidelines (version 1.0, July 2025) and the CGIAR report template. Rules in `logos/brands/cgiar.md`.

## Use it

1. Copy this folder to `reports/<topic>-<year>/`, all lowercase. Git ignores `reports/`.
2. Delete the `template` block of `report.yml` and fill the rest, including the headline number in `statement`.
3. Write `content/report.md`. Every number comes from a file in `output/` or from a published report named under "Read more". The authors write the recommendations.
4. Render with `python3 script/render.py reports/<folder>`. `tests/check-report.py` fails a brief over two pages. Cut text, never the type size.

## What is in this folder

| Path | Content |
|---|---|
| `report.yml` | Settings, the headline number and the contacts, and the source of the template |
| `content/report.md` | The six sections with model wording and placeholders |
| `decisions/README.md` | Note for the sources behind the numbers and who approved the recommendations |
