# Templates

maniva-reports holds the rules and the inputs to produce reports, and no report. Every report starts from a folder here and is built in `reports/`, which git ignores, or in the repository of the work it describes.

| Template | Type | Start here when | Source |
|---|---|---|---|
| [blank/](blank/) | Any | You want the bare skeleton of every type, with no model wording | None |
| [technical-report/](technical-report/) | `technical` | You report the results of a set of trials to partners and CGSpace | maniva |
| [annual-report/](annual-report/) | `annual` | You report one year of a programme to CGIAR and PRMS | maniva |
| [dta-technical-report/](dta-technical-report/) | `technical`, `cover_style: dta_technical` | You report one piece of work of the CGIAR Accelerator on Digital Transformation | maniva, with the layout of the Accelerator's draft template for technical reports |
| [policy-brief/](policy-brief/) | `policy_brief` | You put one message from the evidence before decision makers, in two pages | maniva, following the CGIAR Brand Guidelines and report template |
| [working-paper/](working-paper/) | `working_paper` | You argue one point from evidence, such as what a tool does | Youngberg and de Sousa 2026, https://doi.org/10.5281/zenodo.25092615 |

`tests/synthetic-example-annual/` is the test case of the annual workflow, on synthetic data with known answers. It is not a template.

## Themes

The look of a report comes from a theme in `themes/`. Each theme names the documents it follows in its `source` block.

| Theme | For | Source |
|---|---|---|
| `cgiar` | Every report, the default | CGIAR Brand Guidelines, version 1.0 (July 2025), and the CGIAR report template, from CGIAR communications. Rules in `logos/brands/cgiar.md` |
| `cgiar-dta` | Working papers and reports of the CGIAR Accelerator on Digital Transformation | The same, with the Digital Transformation version of the report template and the Accelerator's draft template for technical reports, version 1 |
| `blue` | The stories layout | Annual Report 2025 of the Alliance of Bioversity International and CIAT. Handle or DOI to be added |

## Use a template

1. Copy the folder to `reports/<country>-<programme>-<year>/`, all lowercase.
2. Delete the `template` block of `report.yml`.
3. Follow `SKILL.md`. Replace every `{placeholder}` with a value from `output/`, and every generic name, such as Crop A, Site 1 or Entry 1, with the real one.

## Add a template

A report by others joins this repository only as a template, after it is published. Do these four things before you open the pull request.

1. **Publish the report first.** It needs a CGSpace handle or a DOI.
2. **Take out all data.** No trial data, participant counts, results, names of entries, places or people, figures, tables, `output/` files or analysis scripts tied to one trial set. Keep the structure, the section order, the figure set and the model wording, with `{placeholders}` for numbers and generic names for entries, sites and districts.
3. **Credit the source.** Fill `template.derived_from` in `report.yml` with the title and the handle or DOI, and `template.acknowledgement` with the authors. Repeat both under Source in the template README and in the table above. A template the maniva team develops itself sets `template.origin: maniva` instead.
4. **Run the check.** `python3 tests/check-templates.py` fails when a template lacks its source, holds an output file, or when any report folder is tracked under `reports/`.
