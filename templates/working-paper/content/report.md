# {title}. {subtitle}

<!-- Template, not a report. A working paper argues one thing from evidence, for colleagues and
     partners. Its sections are unnumbered. Every {placeholder} takes a number from
     output/tables/overview.csv. A script of the paper can fill them, so the text and the
     numbers never drift apart. Follow "Working paper" in docs/report-standard.md. -->

## Key highlights

- **What the tool or method does, in one line.** Name the uses it served.
- **First use.** The result with its number, such as {n_sites} sites linked in {seconds} s.
- **Second use.** The result with its number.
- **A finding.** The result with its number, and where it is largest.
- **What it saves.** The comparison with the usual route, with its number.

## Background

Say why the problem matters and what it has cost so far, with a cited figure.

Say what maniva is in one sentence (de Sousa et al. 2026), and which layer or tool this paper describes.

## Objective

Say what the paper shows and which examples show its range, in one paragraph.

## How it works

Say where the tool sits in a larger programme or deliverable, and what it takes as input and returns.

| Component | What it returns | Source and resolution |
|---|---|---|
| {component} | {what} | {source, resolution} |

### Install it first

Say what the user installs, where it runs, and the commands.

### Ways to use it

- **Ask an AI assistant.** What the user asks in plain words, and what the assistant does.
- **From a chat app.** What happens where the assistant cannot run code.
- **Without AI.** How the scripts run on their own.

### Data for the examples

Name each source of the examples, with its citation and licence.

## First example, {use case}

Place the example in the decision it serves. Say what the data are and how many units were usable, with the n.

![Figure of the first example](output/figures/fig01-{name}.png)

*Figure 1. What the figure shows, the n, the definitions of every index, and the sources.*

Lead with the finding, then the spread with its numbers. Say why the spread matters for the decision.

<!-- insert: output/tables/table-{name}.csv -->

*Table 1. What the table holds, its units and sources.*

### Where it sits in the pipeline

1. **Data.** Where the data come from.
2. **This step.** What the tool adds.
3. **Next step.** What the output feeds.
4. **Decision.** Who decides what with it.

Say which steps the paper covers and which claims it does not make.

## Second example, {use case}

Show the tool on a question with a different user, to show its range. Lead with the finding and its number.

![Figure of the second example](output/figures/fig02-{name}.png)

*Figure 2. What the figure shows, the definitions and the sources.*

## Speed

Give the total time and the comparison with the usual route for the same request, with the numbers.

![Time per request](output/figures/fig03-speed.png)

*Figure 3. What was timed, where, on which network and on which day. Times vary with the network.*

## Why it matters

Say who can now do what they could not do before, and the decision it improves.

Say how the work stays repeatable and citable, following the FAIR principles (Wilkinson et al. 2016).

Say what the tool does to keep AI assistants from producing confident errors.

## Limitations and next steps

Say what the values are and are not, what the examples cover, what was not tested and why, how the tool is checked, and what comes next.

## Data and code availability

Name every source, its version, licence and the date it was read, one per line.

- **{Source}.** {Citation}, {licence}.

Name the packages and versions behind every computed value, the analysis level and where the code, result tables and figure data are kept, without per-farm or per-person tables.

## References

<!-- Every report cites maniva and maniva-reports. The renderer adds the statement of template/colophon.yml and keeps these references. -->

- de Sousa K, Laporte M-A, Youngberg B, Cremaschi A, Chase R, Rouard M, Guignon V, van Etten J. 2026. maniva. An open commons for agricultural research. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.24011051
- de Sousa K, Youngberg B. 2026. maniva-reports. AI-assisted reproducible reports from research data. Version 0.1.0. Zenodo. https://doi.org/10.5281/zenodo.25237044
- Wilkinson MD, Dumontier M, Aalbersberg IJ, Appleton G, Axton M, Baak A, et al. 2016. The FAIR Guiding Principles for scientific data management and stewardship. Scientific Data 3, 160018. https://doi.org/10.1038/sdata.2016.18
- Only the works cited in the text.
