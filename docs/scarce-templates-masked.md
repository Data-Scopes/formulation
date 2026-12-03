# Do common templates hide scarce ones?

*2026-12-03 · from STEPT_graph_a3 ([NOTES](proofs/multi-template-registry/STEPT_graph_a3-appointment-hinge.md))*

Yes. Mostly through how we measure, not just through their weight. A template at about 1% of a year can be one of the largest tracks in the corpus: scarce does not mean unimportant.

## Case in point: appointments

A new member taking his seat and being welcomed is about 1% of resolutions in any one year, but thousands over 1690–1795. Our formula for it searched only for *verwelkomt*. That missed the earlier spellings (*verwellekomt*, and before 1700 *verwillecompt*) and the main formula, *sessie genomen*. Until 1730 it found none of the appointments the classification identifies, and no overall metric showed it.

## How common templates hide scarce ones

1. **Thresholds and shares are set by the common tracks.** Minimum counts and per-year shares drop anything around 1% of a year.
2. **Shared endings merge routes.** Nearly every track ends in *goedgevonden*. A rare route joins the common one there and is no longer visible as a route of its own.
3. **Overall metrics hide 0% tracks.** Cover across all resolutions can look excellent while one track is completely missed.
4. **Effort follows frequency.** We refine the wordings of what we see often, which makes the common tracks still more dominant.

## Countermeasures

- **Group resolutions by their opening formula** before counting transitions. Among appointment-opened resolutions, the appointment route is the main route.
- **Choose candidate templates by absolute count across years,** not by share of a single year.
- **Report cover per track** as well as overall.
- **Rank transitions by association strength,** not raw counts. Lift asks how much more often B follows A than B occurs anyway. A transition into the near-universal *goedgevonden* gets a lift of about 1. A tight but rare link such as welcome → *sessie genomen* gets a lift in the tens. Lift rewards tiny counts, so pair it with a minimum count pooled across years.
