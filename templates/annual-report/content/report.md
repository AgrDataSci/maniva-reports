# {programme} in {country}

<!-- Template, not a report. Every {placeholder} takes a number or name from output/tables/.
     Trial 1, Entry 1 and District 1 stand for the real names. Keep the seven sections of the
     CGIAR annual technical report and drop any part the data and the programme cannot fill.
     Follow docs/annual-report-standard.md. -->

## Section 1: Fact sheet and executive summary

<!-- class: factsheet -->
| Field | Value |
|---|---|
| Programme | {programme}, {crop} breeding in {country} |
| Data producer | {data_producer} |
| Implementing partner | {implementing_partner} |
| Project leader | {project_leader} |
| Project managers | {project_managers} |
| Reporting year | Trials that started in {reporting_year}, with the record of all trials since {first_year} |
| Geographic scope | {country}, {n_districts_total} districts since {first_year}, {n_districts_year} of them in {reporting_year} |
| Crop | {crop} (*{scientific_name}*) |
| Funders | {funders with award numbers} |
| Data | tricot-data, https://doi.org/10.5281/zenodo.17112491, CC0 1.0 |

<!-- class: yearbox -->
| | {reporting_year} | {first_year} to {reporting_year} |
|---|---:|---:|
| Trials | {n} | {n} |
| Participants registered | {n} | {n} |
| Women among participants | {n} ({pct}%) | {n} ({pct}%) |
| Entries tested | {n} | {n} |
| Districts | {n} | {n} |
| Plots rated better than the local variety | {pct}% of {n} | {pct}% of {n} |

The {programme} programme in {country} tested {n_entries_year} {crop} entries with {n_participants_year} farmers in {n_trials_year} tricot trials that started in {reporting_year}. Since {first_year} the programme has run {n_trials_total} trials with {n_participants_total} farmers in {n_districts_total} districts. Name the main zones. The trials follow the tricot approach (de Sousa et al. 2024). Name the data producer and partner, and say that all data are open in tricot-data.

Lead with the clearest signal of the year, with its n, and how it compares with the first year.

Say whether farmers singled out one entry this year, with the trial, the number of farmers and the p-value. Say which trials hold rankings up to an earlier stage only.

Say whether any entry stood out across seasons, with the count of top-three places among the trials that ranked it.

Say how the pipeline changed, such as the share of entries new to the programme's tricot trials and the entries kept as comparisons.

## Section 2: Progress towards outcomes

This section holds the programme's end-of-project outcomes, the status the programme assigns to each and its narrative. maniva-reports never sets a status. When the programme has not given its outcomes, show only the evidence the trial data can attach to an outcome once the programme names it.

| Outcome, as named by the programme | Status | Evidence from the trial data |
|---|---|---|
| Farmers evaluate new varieties on their own farms | To be set by the programme | {n_participants_total} participants in {n_trials_total} trials since {first_year}, {n_participants_year} in {reporting_year} |
| New entries outperform farmers' own varieties | To be set by the programme | {pct}% of {n} plots rated better than the local variety since {first_year}, {pct}% in {reporting_year} |
| Evaluation reaches women farmers | To be set by the programme | {pct}% women since {first_year}, {pct}% in {reporting_year} |

## Section 3: Results of the {reporting_year} season

Say who ran the trials of the year, how they were grouped and which reached a final ranking of overall preference. The others show early agronomic performance, not preference.

| Trial | Group | Start | Entries | Registered | Indicator | Farmers ranking | Entries differ | Better than local |
|---|---|---|---:|---:|---|---:|---|---:|
| Trial 1 | {group} | {month year} | {n} | {n} | Overall preference, post-harvest | {n} | {Yes or No} (p = {p}) | {pct}% of {n} |
| Trial 2 | {group} | {month year} | {n} | {n} | Plant survival, reproductive | {n} | {Yes or No} (p = {p}) | {pct}% of {n} |

![Log-worth of the entries in the trials of the year](output/figures/fig04-year-results.png)

*Figure 1. Log-worth of each entry with its 95% interval, from one Plackett-Luce model per trial (Turner et al. 2020). Overall preference where farmers gave it, an interim trait elsewhere. Grey marks trials where the entries do not differ at the 5% level. Above zero means preferred more often than the average entry.*

**{Group}, first season.** Name the entry with the highest log-worth, its role in the metadata, its standard error and the number of farms that ranked it. When few farmers ranked many entries, treat the leading entries as a group to test again.

**Comparison with the local variety.** Give the range of plots rated better than the farmer's own variety across the trials of the year. Say which measured traits were recorded and why they are or are not analysed here.

## Section 4: Quantitative overview of key results

Give participation by year since the start, and the share of women in each year. Say where gender was not recorded.

![Participants by year and gender](output/figures/fig02-participants.png)

*Figure 2. Participants registered in tricot trials by the year the trial started, women, men and gender unknown. Source tricot-data, read on {date}.*

<!-- split -->
![Map of trial sites](output/figures/fig01-map.png)

*Figure 3. Trial sites by the year the season started, sized by participants. Coordinates rounded to two decimals in the published data. Equal Earth projection. Boundaries indicative.*

| District | Since {first_year} | {reporting_year} |
|---|---:|---:|
| District 1 | {n} | {n} |
| District 2 | {n} | {n} |

Name the zones the trials covered and the share of participants in the districts of the table. District names follow the data as recorded.

Give the number of entries tested since the start, and how the set changed from year to year.

![Entries tested by year](output/figures/fig03-entries.png)

*Figure 4. Entries tested by year, new to the programme's tricot trials or tested in an earlier season. Entries are counted by the name recorded in the data.*

Say whether any entry stood out across seasons, among entries ranked in three or more trials.

![Record of entries across trials](output/figures/fig06-entry-record.png)

*Figure 5. Entries ranked for overall preference in three or more trials, by the share of those trials in which farmers placed them in the top three. Labels give the count. One Plackett-Luce model per trial with at least {min_rankings} rankings.*

**Candidate results for PRMS.** List what the data support now. An entry is an innovation-development candidate only when it reaches a top-three place in at least half of three or more trials. The PRMS focal point reviews this list before submission.

| PRMS type | Result | Evidence |
|---|---|---|
| Knowledge product | Open trial data of the {programme} tricot trials in {country}, {first_year} to {reporting_year} | {n_trials_total} trials, {n_participants_total} participants, CC0 1.0, https://doi.org/10.5281/zenodo.17112491 |
| Knowledge product | This annual report, once on CGSpace | Handle to be issued |

**Reporting fields and suggested tags.** The table holds every field of the CGIAR results framework, filled or empty. maniva suggests the Impact Areas, SDGs and readiness level from the data with fixed rules, and the programme confirms or changes them. A principal score is left to the programme. Farmers who ranked varieties are participants and are not counted as people trained.

<!-- insert: output/tables/reporting-fields.csv -->

## Section 5: Partnerships

Name the data producer, the implementing partner and the data manager, and the number of people credited in the trial metadata.

| Institution | Role in the trials | Trials | People credited |
|---|---|---:|---:|
| {institution} | Data producer | {n} | {n} |
| {institution} | Implementing partner | {n} | {n} |

| Name | Institution | Role | Trials |
|---|---|---|---:|
| {name} | {institution} | {role} | {n} |

## Section 6: Portfolio linkages

Name the programme the trials ran under and the awards that fund them. The programme names its links to CGIAR science programmes and accelerators here.

| Funder | Award | Number | Trials |
|---|---|---|---:|
| {funder} | {award} | {number} | {n} |

## Section 7: Key result story

### One sentence that states the result

One sentence with the result and its n, for a reader who stops here.

Say how the evidence was produced, in plain words, as a farmer or a partner would see it.

Give the trend with its numbers, and the uncertainty that shows whether it is larger than the play of chance.

Say why the result matters for the decision it informs.

Say what the result does not show.

![Share of plots rated better than the local variety](output/figures/fig05-vs-local.png)

*Figure 6. Plots rated better than the farmer's local variety by the year the trial started, with 95% intervals from a bootstrap over farms. Labels give the number of plots. The dashed line marks half of the plots.*

## Limitations and next steps

- Which trials hold rankings up to an earlier stage only.
- How many trials gave enough overall rankings to fit a model.
- What the comparison with the local variety pools across years.
- Which measured traits were left out and why.
- How entries are counted, and whether names may refer to the same line.
- Which reporting fields are empty because the programme has not given them.
- Where the analysis ran and its analysis level.

## Data availability

The trial data are in tricot-data, https://doi.org/10.5281/zenodo.17112491, under CC0 1.0, read at the commit recorded in `metadata/provenance.json`. Any AI assistant reaches them through maniva, https://github.com/AgrDataSci/maniva, by asking for the {programme} trials in {country}. Say where the code and the aggregated result tables of this report are kept.

## References

<!-- Every report cites maniva and maniva-reports. The renderer adds the statement of template/colophon.yml and keeps these references. -->

- de Sousa K, Laporte M-A, Youngberg B, Cremaschi A, Chase R, Rouard M, Guignon V, van Etten J. 2026. maniva. An open commons for agricultural research. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.24011051
- de Sousa K, Youngberg B. 2026. maniva-reports. AI-assisted reproducible reports from research data. Version 0.1.0. Zenodo. https://doi.org/10.5281/zenodo.25237044
- de Sousa K, van Etten J, Manners R, et al. 2024. The tricot approach. An agile framework for decentralized on-farm testing supported by citizen science. A retrospective. Agronomy for Sustainable Development 44, 8. https://doi.org/10.1007/s13593-023-00937-1
- Turner HL, van Etten J, Firth D, Kosmidis I. 2020. Modelling rankings in R. The PlackettLuce package. Computational Statistics 35, 1027 to 1060. https://doi.org/10.1007/s00180-020-00959-3
