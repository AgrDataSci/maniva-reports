# Decisions for this report

The report follows the decision records of tricot-analysis-workflows at commit `{commit}`. This file records where the analysis departs from them, so that a later run can close each gap. Delete the rows that do not apply and add your own.

| Topic | Decision record | What this analysis did | To do in the next run |
|---|---|---|---|
| Overall preference | `ranking.md` | Which overall-type question and moment was used | |
| Worth and intervals | `ranking.md` | Plackett-Luce from PlackettLuce in R, or pyPlackettLuce with its version | |
| Do entries differ | `ranking.md` | The test used | |
| Few answers | `ranking.md` | How entries ranked on few farms were reported | |
| Check varieties | `ranking.md` | Whether `metadata.genotypes.role` was filled, and the probability of beating a check | |
| Trait agreement | `trait-associations.md` | Kendall tau per farm, with or without pair weights | |
| Groups | `socioeconomic-heterogeneity.md` | The minimum answers per group and the number of trials that qualified | |
| Yield | `data-quality.md` | Unit, sampling rule and how zero or missing weights were handled | |
| Reasons | Report standard | Keyword coding, languages and who reviewed the themes | |
| Entry type | Report standard | Where the type of each entry came from | |

Say here when a section of `content/report.md` is left out of one rendered version through `exclude_sections` in `report.yml`.
