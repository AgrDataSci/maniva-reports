# Technical report template

A technical report gives the results of a set of tricot trials to the partners who ran them and to CGSpace. This template holds the structure, the section order, the figure set and model wording of one such report, with every datum, name, place and result taken out.

**Source.** Adapted from the technical report on the 2025 tricot trials of the ICAR-Bioversity Annual Workplan in India, by Jai C Rana, Sarika Mittra, Rashmi Yadav, Harinder Vishwakarma and Kauê de Sousa. Its handle or DOI is still to be added to `template.derived_from` in `report.yml`. No data of that report are kept here.

## Use it

1. Copy this folder to `reports/<country>-<programme>-<year>/`, all lowercase. Git ignores `reports/`, so the report never enters this repository.
2. Delete the `template` block of `report.yml` and fill the rest.
3. Follow `SKILL.md` from the preflight on. Replace every `{placeholder}` in `content/report.md` with a value from `output/`, and every generic name (Crop A, Site 1, Entry 1) with the real one.
4. Record in `decisions/README.md` where the analysis departs from a decision record.
5. Rewrite this README with the question, the data, the status and what the results cannot support.

## What is in this folder

| Path | Content |
|---|---|
| `report.yml` | Settings with placeholders, and the source of the template |
| `content/report.md` | Section structure and model wording, with placeholders |
| `content/reason-themes.yml` | Starter list of themes to code farmers' reasons, in English |
| `decisions/README.md` | Table for departures from the decision records |
