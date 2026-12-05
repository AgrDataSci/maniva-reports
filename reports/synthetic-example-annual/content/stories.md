# Synthetic Example Programme

## At a glance

**This report is built on synthetic data.** The programme, crop, country, districts, entries and people are invented in `tests/fixtures/`. It shows the stories layout of maniva-reports and speaks for no real programme. The photos come from real tricot trials and workshops and illustrate the method only. They do not show the synthetic trials.

<!-- numbers -->

- **220** farmers took part in two trials that started in 2024
- **370** farmers since 2023, in four trials
- **8** entries of examplebean, the invented crop
- **68%** of 294 plots rated better than the farmer's own variety in 2024
- **43%** of the 2024 participants were women, 94 of 220
- **4** synthetic districts

<!-- story-index -->

## Farmers find the true favourite in one season
<!-- story: photo=benin-26.jpg colour=1 group="Stories from the trials" -->

In the synthetic trial SYN24A, 98 farmers ranked SYN-01 first among 8 entries, the entry the fixture was built to favour.

The fixture draws each farmer's ranking from a model with known worths, so the right answer is known. One Plackett-Luce model on the 98 rankings put the entries in the true order and separated them clearly (p < 0.001).

> One season with a hundred farmers was enough to find the favourite.
>
> Ada Example, Synthetic Scientist, a synthetic person

SYN-01 had the highest log-worth (1.18, standard error 0.27, ranked on 37 farms), followed by SYN-02 (1.11, 0.27, 39 farms). SYN-08 came last (-1.94, 0.38, 34 farms).

![Log-worth of the entries in the 2024 trials](output/figures/fig04-year-results.png)

*Figure 1. Log-worth of each entry with its 95% interval, from one Plackett-Luce model per trial (Turner et al. 2020). Overall preference where farmers gave it, drought tolerance at the reproductive stage elsewhere. Grey marks a trial where the entries do not differ at the 5% level. Synthetic data.*

The smaller trials of 2023, with 62 and 45 rankings of 6 entries, recovered the order less well. Fewer answers give a rougher order, and a report says so.

## Seven in ten plots beat the local variety
<!-- story: photo=tanzania-19.jpg colour=2 group="Stories from the trials" -->

Farmers rated 70% of 615 test plots better than their own variety, across three trials and 205 farms since 2023.

The question is simple. After the harvest, each farmer says whether each test plot did better or worse than the variety they usually grow. It shows whether the new entries are worth the change.

> The comparison with the local variety is the one farmers ask about first.
>
> Ada Example, Synthetic Scientist, a synthetic person

The share was 73% of 321 plots in 2023 and 68% of 294 plots in 2024. The intervals overlap, so the two years do not differ.

![Share of plots rated better than the local variety](output/figures/fig05-vs-local.png)

*Figure 2. Plots rated better than the local variety by year, with 95% intervals from a bootstrap over farms. Synthetic data.*

## An early signal from the second trial
<!-- story: photo=training-pots-abc.jpg colour=3 group="Stories from the trials" -->

The second 2024 trial, SYN24B, has rankings up to the reproductive stage only, from 100 farmers.

Its entries did not differ in drought tolerance at that stage (p = 0.28). That is a result, and it is early. The final ranking of overall preference will show whether the entries differ where farmers make their choice.

![Hands holding a seedling](photo:benin-29.jpg)

The trial stays in the record as an early signal and not as a finding about the entries.

<!-- end-stories -->

## Limitations and next steps

- Every number comes from synthetic data and describes no real trial.
- The photos illustrate tricot trials in general and were taken in real trials and workshops. None shows the synthetic trials.
- Run `tests/check-synthetic.py` after any change to the analysis code.

## Data availability

The synthetic trials are in `tests/fixtures/tricot-data/`, built by `tests/fixtures/make-synthetic-trials.py` with a fixed seed. Real trial data are in tricot-data, https://doi.org/10.5281/zenodo.17112491. The photos are in tricot-workshop, https://github.com/AgrDataSci/tricot-workshop, with their credits.

## References

- Turner HL, van Etten J, Firth D, Kosmidis I. 2020. Modelling rankings in R. The PlackettLuce package. Computational Statistics 35, 1027 to 1060. https://doi.org/10.1007/s00180-020-00959-3
