# Annual report template

An annual report gives one year of a programme and its record since the start, in the seven sections of the CGIAR annual technical report, with candidate results for PRMS and a key result story. This template holds the structure, the section order, the figure set and model wording of one such report, with every datum, name, place and result taken out.

**Source.** Adapted from the 2024 annual technical report of the PABRA bean tricot trials in Tanzania, built on open data produced by CIAT with TARI. Its handle or DOI is still to be added to `template.derived_from` in `report.yml`. No data of that report are kept here.

## Use it

1. Copy this folder to `reports/<country>-<programme>-<year>/`, all lowercase. Git ignores `reports/`, so the report never enters this repository.
2. Delete the `template` block of `report.yml` and fill the rest.
3. Follow `SKILL.md` from the preflight on, and `docs/annual-report-standard.md`. Replace every `{placeholder}` in `content/report.md` with a value from `output/tables/`, and every generic name (Trial 1, Entry 1, District 1) with the real one.
4. Record in `decisions/README.md` where the analysis departs from a decision record.
5. Rewrite this README with the question, the data, the status and what the results cannot support.

`tests/synthetic-example-annual/` runs the full annual workflow on synthetic data with known answers, if you want to see each output before you run your own.

## What is in this folder

| Path | Content |
|---|---|
| `report.yml` | Settings with placeholders, reporting fields, and the source of the template |
| `content/report.md` | The seven sections with model wording and placeholders |
| `decisions/README.md` | Table for departures from the decision records |
