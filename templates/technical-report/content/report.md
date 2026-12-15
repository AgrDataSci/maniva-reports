# Farmer evaluation of crop varieties in {country} with the tricot approach. Results from the {year} {programme} trials

<!-- Template, not a report. Every {placeholder} takes a number or name from a file in output/.
     Crop A, Site 1 and Entry 1 stand for the real names. Keep the order of sections and the
     way each one leads with its finding, and drop any part the data cannot fill.
     Follow docs/report-standard.md. -->

## Summary

In {year}, {n_farmers} farmers in {n_regions} {region_word} tested {n_entries} varieties and landraces of {n_crops} crops on their own farms, using the tricot approach. The {n_trials} trials ran under the {programme}, with {partners} as partners. All data are public in tricot-data, the data layer of maniva.

- **Farmers found clear winners in {n_trials_differ} of {n_trials} trials.** Name the trials where rankings separated the entries.
- **Name the pattern among the leading entries.** For example, entries with local names led most trials, or released checks ranked last in some.
- **Test entries beat the farmer's own variety in {pct_better_local}% of plots.** Farmers rated {n_plots_better} of {n_plots_local} test plots as better than what they currently grow. Name the exception, if any.
- **Say what drives preference.** Give the share of farmers who named the leading reason, and the reasons that explain rejections.
- **Say whether rankings hold across sites.** When they change, recommendations hold per location.
- **Say what needs attention.** Completion of the final ranking ({n_completed} of {n_farmers}, {pct_completed}%), the share of women ({pct_women}%) and the number of farms per entry.

## Background

Say what tricot is in two or three sentences for a reader new to it. tricot stands for triadic comparison of technology options. Each farmer grows three varieties drawn at random from a larger set and ranks them for a few traits. Many small rankings combine into one robust ranking of all the varieties.

Place the trials in the history of tricot work in the country or crop, from tricot-data.

| Phase | Years | Crops | tricot trials | Farmers | Lead and funding |
|---|---|---|---:|---:|---|
| {earlier_phase} | {years} | {crops} | {n} | {n} | {lead}. {funders} |
| {programme} | {year} | {n_crops} crops | {n_trials} | {n_farmers} | {lead}. {funders} |

Say what the programme does beyond the trials, and which part this report covers, the part with open, farmer-generated data.

## Trials and methods

{n_trials} trials ran at {n_sites} locations between {first_month} and {last_month}. Name who worked with farmers at each location.

![Map of the trial locations](output/figures/fig01-map.png)

*Figure 1. Trial locations, farmers registered and crops tested in {year}. Equal Earth projection. Boundaries are indicative.*

| Crop | Location | Region | Season | Entries | Farmers registered | Completed final ranking |
|---|---|---|---|---:|---:|---:|
| Crop A | Site 1 | Region 1 | {season} | {n} | {n} | {n} |
| Crop A | Site 2 | Region 2 | {season} | {n} | {n} | {n} |
| Crop B | Site 1 | Region 1 | {season} | {n} | {n} | {n} |

**Design.** Each farmer received a package of three entries, labelled A, B and C, and grew them next to the usual crop under usual management. Say what the entries combine, such as released varieties, elite lines and local landraces.

**Data collection.** Say how the data were recorded and stored, then list the collection moments.

1. Registration. Farmer profile, farm size, seed source and management practices.
2. After the reproductive stage. The traits ranked at this moment.
3. Post-harvest. Rankings for maturity and overall preference, the comparison of each entry with the farmer's own variety, any measured trait with its unit, and the reasons for the best and worst entry.

**Analysis.** We fitted a Plackett-Luce model to the rankings of each trial and trait (Turner et al. 2020). The model returns a log-worth per variety, where zero is the trial average and higher values mean farmers preferred the variety more often. A likelihood ratio test checks if the varieties differ at all. We measured agreement between traits with Kendall's tau within each farm. Say how free-text reasons were coded, and in which languages they were given.

Say where the analysis ran (R workflow, or Python with the maniva ports and their versions) and its analysis level.

## Participants

The trials registered {n_farmers} farmers in {n_villages} villages, of whom {n_women} ({pct_women}%) were women. Give the range of the share of women across trials, and name the trials at each end.

Describe the typical participant from the registration data.

- Median age, overall and by gender.
- Median farm size, and the share of farms at or below a size that matters locally.
- Seed sources, with the n of farmers who answered.
- The share who already grow the crop they tested.
- The number who had joined a tricot trial before.

{pct_completed}% of registered farmers completed the final ranking. Name the trials with full completion and those where it fell.

![Farmers registered and completing per trial, and share of women](output/figures/fig02-participation.png)

*Figure 2. Farmers registered and completing the final ranking, and share of women, per trial.*

## Variety performance

Farmers separated the varieties in {n_trials_differ} of the {n_trials} trials. The table gives the three entries farmers preferred most in each trial. Worth is the probability that an entry is ranked first among all entries of the trial. The p-value tests whether the entries differ in overall preference.

| Trial | Farmers | First | Second | Third | Worth of first | Worth if all equal | p-value |
|---|---:|---|---|---|---:|---:|---:|
| Crop A, Site 1 | {n} | Entry 1 | Entry 2 | Entry 3 | {worth} | {1/k} | {p} |
| Crop A, Site 2 | {n} | Entry 4 | Entry 1 | Entry 5 | {worth} | {1/k} | {p} |

In the figures below, points are log-worth estimates and bars are 95% intervals. Say which colour marks trials where the entries differ (p < 0.05).

### Crop A

Lead with the clearest result for the crop, the entries farmers singled out and the worth they hold. Say where the released check or the farmer's own variety ranked. Name the sites with no reliable differences, and why, such as few farmers completing the ranking.

![Log-worth of Crop A entries at each site](output/figures/fig03-crop-a.png)

*Figure 3. Overall preference for Crop A entries at Site 1, Site 2 and Site 3.*

<!-- One subsection and one figure per crop group of figure_groups in report.yml. -->

### Rankings change across sites

Say whether the same entries ranked alike from one site to the next, with the range of rank correlations between sites. When they differ, variety advice applies to the site that produced it.

### Test entries against the farmer's own variety

Farmers rated {pct_better_local}% of test plots ({n_plots_better} of {n_plots_local}) as better than the variety they currently grow. Name the trials at each end. A score with no variation says little about the entries and points to a need to review how the question was asked there.

![Share of test plots rated better than the farmer's own variety, per trial](output/figures/fig08-local.png)

*Figure {n}. Test plots rated better than the farmer's own variety, per trial.*

## Yield

Say whether farmer preference follows the measured trait. On each farm, order the three entries by the measured value and compare that order with the farmer's overall ranking. Give the mean Kendall tau across {n_farms_yield} farms and the share of farms where the two orders are identical. Say where agreement is strong and where it is weak.

Say what the measurements support. Name the unit, how sites applied the protocol, and any values that show the protocol was applied differently. A zero plot weight is never a yield. Follow `decisions/data-quality.md` in tricot-analysis-workflows.

## What drives farmer preference

Give the mean Kendall tau of each ranked trait with overall preference, from the strongest to the weakest.

![Kendall tau between each trait and overall preference](output/figures/fig09-trait-agreement.png)

*Figure {n}. Agreement of each trait with overall preference within farms, pooled across trials.*

Give the reasons farmers named for their best entry, with the n of farmers who answered and the share per theme. Then the reasons to reject an entry, which often differ.

![Themes farmers gave for their most and least preferred entry](output/figures/fig10-reasons.png)

*Figure {n}. Reasons farmers gave for their most and least preferred entry, coded into themes. A farmer can mention several themes.*

Say where sites differ sharply, and whether part of the contrast may come from how each field team asked and recorded the question.

### Women and men

Compare rankings by gender only in trials with at least {min_group_n} women and {min_group_n} men, and say how many trials qualified. Say where the groups agree, where they differ with the p-value, and how the reasons differ. Call the results exploratory when few trials qualify.

## Limitations and next steps

Lead with what the trials deliver, then the changes that would make the next round stronger.

1. **Match the number of entries to the number of farmers.** Give the farms per entry in the largest and smallest trials.
2. **Keep farmers to the end.** Name the trials that lost farmers before the final ranking.
3. **Standardise measurement.** One protocol, with fixed units and sampling, across all sites.
4. **Record the type of each entry.** Released variety, elite line, landrace or check, in the trial metadata.

Other points to keep in mind when reading the results.

- One season per site. Rankings change across sites and years.
- How reasons were coded, and whether a native speaker reviewed the themes.
- Where the estimates were computed and the analysis level.

Say what the next season can build on.

## Data availability

All data behind this report are open under CC0 1.0 in [tricot-data](https://github.com/AgrDataSci/tricot-data), archived on Zenodo at [doi.org/10.5281/zenodo.17112491](https://doi.org/10.5281/zenodo.17112491). The {n_trials} trials carry the programme name {programme} in their metadata. Each trial is one JSON file, listed in `datasets.csv`.

tricot-data is the data layer of [maniva](https://github.com/AgrDataSci/maniva), an open commons for agricultural research. Anyone, including an AI assistant, can reach the protocols, the data and the analysis workflows from that single entry point. Site coordinates are rounded to two decimals to protect participants.

## Contributors

| Name | Affiliation | Role |
|---|---|---|
|  |  |  |

## Acknowledgements

Thank the {n_farmers} farmers who grew, observed and ranked the varieties. Name the programme that implemented the trials and its funder, and the funders of data curation and publication with their grant numbers.

## References

<!-- Every report cites maniva and maniva-reports. The renderer adds the statement of template/colophon.yml and keeps these references. -->

- de Sousa K, Laporte M-A, et al. Global multi-crop agricultural trial data supported by citizen science. Zenodo. https://doi.org/10.5281/zenodo.17112491
- de Sousa K, Laporte M-A, Youngberg B, Cremaschi A, Chase R, Rouard M, Guignon V, van Etten J. 2026. maniva. An open commons for agricultural research. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.24011051
- de Sousa K, Youngberg B. 2026. maniva-reports. AI-assisted reproducible reports from research data. Version 0.1.0. Zenodo. https://doi.org/10.5281/zenodo.25237044
- de Sousa K, van Etten J, Manners R, et al. (2024). The tricot approach. An agile framework for decentralized on-farm testing supported by citizen science. A retrospective. Agronomy for Sustainable Development 44, 8. https://doi.org/10.1007/s13593-023-00937-1
- Turner HL, van Etten J, Firth D, Kosmidis I (2020). Modelling rankings in R. The PlackettLuce package. Computational Statistics 35, 1027-1057. https://doi.org/10.1007/s00180-020-00959-3
