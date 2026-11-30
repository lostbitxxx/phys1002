# Plan for Section IV (Discussion)

Write **IV.A–IV.C** only. Do not edit Section I, `paper/section_II.tex`, or `paper/section_III.tex`.

Style: tone, sentence structure, and technical detail of the three papers in `writing-style/` (Li, Sedrakian, and Alford, arXiv:1911.00276; Ferreira et al., arXiv:2105.06239; Miao et al., arXiv:2402.02799). This section interprets the counts. It does not repeat Tables II–V or walk through the solver again. One comparison paragraph per external posterior is enough. No new figure.

Scientific source of truth for this paper’s numbers: `paper/section_III.tex` and the files it cites (`results/leave_one_out.txt`, `results/step7_swaps.txt`, `results/scores.csv`). Do not recompute a cut, a gap, or \(n_{\rm split}\).

Rutherford et al. and Jacobi et al. are comparison columns. They did not score this CompOSE catalog. Do not import their survivor counts, and do not treat their credible intervals as additional cuts.

## IV.A What is original

State the contribution in one paragraph, then the contrast.

This paper’s original result is the family-stratified leave-one-out on the 55 scored cold, beta-equilibrated CompOSE tables, together with the baseline \(n_{\rm split}\). The three answers stay the ones in Section III:

- Three hybrid tables pass all four baseline cuts. The nucleonic and hyperonic passer counts are zero.
- The largest exclusive count is the J0740+6620 radius cut for the nucleonic family (4) and the hyperonic family (1), and the J0437−4715 radius cut for the hybrid family (6).
- \(n_{\rm split}/n_0=2.15\) lies below \(n_c(1.4\,M_\odot)\) for every full passer.

The three passers are labeled variants of one quark–hadron-crossover model, not three independent compositions. CompOSE 237, 238, and 239 are KBH(QHC21_BT), KBH(QHC21_CT), and KBH(QHC21_DT): the Togashi-matched QHC21T tables with \((g_V,H)=(1.00,1.52)\), \((1.10,1.55)\), and \((1.20,1.57)\). Cite the model paper printed from those CompOSE pages, in its published form: Kojo, Baym, and Hatsuda, ApJ **934**, 46 (2022), [doi:10.3847/1538-4357/ac7876](https://doi.org/10.3847/1538-4357/ac7876), [arXiv:2111.11919](https://arxiv.org/abs/2111.11919). That paper was written for an earlier NICER radius of J0740+6620. Do not write that QHC21 was constructed to pass the Choudhury, Salmi, or Abbott windows used here.

If a passer radius, tidal deformability, or maximum mass is quoted, copy it from `results/scores.csv` and say so. Stored values:

| CompOSE | \(M_{\mathrm{TOV}}/M_\odot\) | \(\Lambda_{1.4}\) | \(R(1.418\,M_\odot)\) (km) | \(R(2.073\,M_\odot)\) (km) |
| --- | --- | --- | --- | --- |
| 237 | 2.19958433 | 376.010524 | 11.8650451 | 11.8292840 |
| 238 | 2.25751707 | 348.521788 | 11.7555573 | 11.8643553 |
| 239 | 2.31615391 | 350.875537 | 11.7637123 | 11.9867572 |

Round only in display, and say the rounding. These radii are the nonrotating circumferential radii at \(1.418\,M_\odot\). They are not a published \(R_{1.4}\).

### Rutherford et al.

Cite Rutherford, Mendes, Svensson, et al., ApJL **971**, L19 (2024), [doi:10.3847/2041-8213/ad5f02](https://doi.org/10.3847/2041-8213/ad5f02), [arXiv:2407.06790](https://arxiv.org/abs/2407.06790).

What the paper may say, because the Letter says it: the high-density extension is either a three-segment piecewise polytrope or a speed-of-sound model, matched to a chiral-effective-field-theory band. The headline results use that band up to \(1.5n_0\). The data are NICER mass–radius posteriors, including Choudhury et al. for J0437−4715 and an updated J0740+6620, plus gravitational-wave tidal information. The reported 95% ranges for a \(1.4\,M_\odot\) star are \(12.28^{+0.50}_{-0.76}\,\mathrm{km}\) (piecewise polytrope) and \(12.01^{+0.56}_{-0.75}\,\mathrm{km}\) (speed of sound). The same sentence gives the \(2.0\,M_\odot\) radii and the maximum masses \(2.15^{+0.14}_{-0.16}\,M_\odot\) and \(2.08^{+0.28}_{-0.16}\,M_\odot\). Quote the Letter’s abstract for those four pairs. Do not add a second Rutherford interval from a figure.

Allowed comparison: the three passers’ \(R(1.418\,M_\odot)\) lie inside both 95% intervals for \(R(1.4)\), and their \(M_{\mathrm{TOV}}\) lie above the lower edges of both maximum-mass intervals. State that the masses are \(1.418\,M_\odot\) and \(1.4\,M_\odot\), and that a hard window on a named table is not a draw from their posterior. Do not put \(R(2.073\,M_\odot)\) inside their \(R(2.0)\) interval.

What not to say: that their posterior selects QHC21, excludes hyperons, or reproduces the leave-one-out counts. Their parameterization has no nucleonic, hyperonic, or hybrid label.

### Jacobi et al.

Cite Jacobi, Huez, Bernuzzi, and Radice, arXiv:2608.04092v2. It is a preprint. Do not invent a journal volume.

Use the results-section intervals in v2, not the rounded abstract: \(R_{1.4}=11.84^{+0.76}_{-0.71}\,\mathrm{km}\), \(\Lambda_{1.4}=342^{+181}_{-118}\), and \(M_{\max}^{\mathrm{TOV}}=2.17^{+0.23}_{-0.16}\,M_\odot\), medians with 90% intervals, from their Skyrme catalog. The abstract’s \(11.8^{+0.8}_{-0.7}\,\mathrm{km}\) is the same interval rounded. Do not quote both.

What v2 says, and what this section may repeat: the model is a nucleonic Skyrme functional. The prior, and every posterior statement, is conditional on that model space. By construction the functional represents neither a first-order phase transition nor hyperons or deconfined quark matter, and the credible intervals do not bound the softening a hybrid transition could add. Removing one likelihood at a time shifts the medians. Most of the downward shift in \(R_{1.4}\) and \(\Lambda_{1.4}\) is attributed to GW170817 and the NICER measurements of J0437 and J0614; J0030 and J0740 pull those two medians upward; the maximum-mass posterior moves most when J0740 is removed. Their astrophysical product includes four NICER pulsars. This paper’s cuts do not include J0030+0451 or J0614−3329.

Allowed comparison: the three passers’ \(\Lambda_{1.4}\), \(M_{\mathrm{TOV}}\), and \(R(1.418\,M_\odot)\) lie inside those 90% intervals. The only baseline passers are hybrid tables, which lie outside the Skyrme model space, and every scored hyperonic table fails the baseline. That is the difference between a family count and a nucleonic reweighting. Do not write that their knockout excludes hyperons or quark matter. The exclusion is the prior.

Their pressure discussion says the chiral-effective-field-theory likelihood dominates at low density and the astrophysical constraints dominate at about \(2\)–\(3n_0\). \(n_{\rm split}/n_0=2.15\) sits in that intermediate range. Say that the two diagnostics are different objects: theirs is a posterior band, and \(n_{\rm split}\) is the first grid point where two failure groups in this catalog separate. Do not identify \(2.15n_0\) with a quark-onset density.

## IV.B The split density

Interpret Eq. (the \(n_{\rm split}\) result) and Table (passer central densities) only.

\(n_{\rm split}=0.344\,\mathrm{fm}^{-3}\) is below \(n_c(1.4\,M_\odot)\) for CompOSE 237, 238, and 239, whose central densities are \(0.430\), \(0.446\), and \(0.441\,\mathrm{fm}^{-3}\) when rounded to three digits from the stored values \(0.429692493\), \(0.446049710\), and \(0.441247734\). The same three stars have \(n_c(2.07\,M_\odot)\) at \(0.669\), \(0.621\), and \(0.575\,\mathrm{fm}^{-3}\). The separation of the 22 low-mass-only curves from the 15 high-mass-only curves is therefore already inside the density reached at the center of each \(1.4\,M_\odot\) passer.

Kojo, Baym, and Hatsuda place the QHC21 crossover so that explicit nucleonic degrees of freedom stop near \(1.5n_0\) and the sound speed peaks near \(2\)–\(4n_0\). \(n_{\rm split}/n_0=2.15\) lies in that broad range. It is the lowest grid point at which the two failure groups in this catalog have a median gap of at least \(0.1\) and disjoint pressure ranges. It is not a measurement of their sound-speed peak, and it is not evidence that the nucleonic or hyperonic failures are quark matter.

The previous grid point, \(n/n_0=2.10\), has a median gap \(0.269773\) but the ranges still overlap. Mention it only as the reason \(2.15\) is the lowest qualifying point. Do not scan other gaps.

## IV.C Uncertainties

Each item below is already fixed by Sections II and III. State the consequence for the claim. Do not run a new variation.

1. The four baseline cuts use the published headline levels, which are not one credibility. The tidal window is 90%. The mass floor is 68.3%. The two radius windows are 16th–84th percentiles. The common-90% swap is the computed test of that mismatch: nucleonic passers go from 0 to 2, hybrid passers from 3 to 12, and the hybrid exclusive winner changes from J0437−4715 (6) to J0740+6620 (2). The nucleonic exclusive winner stays J0740+6620.
2. Replacing Salmi with Dittmann leaves every exclusive count as in the baseline table. The J0952−0607 floor keeps the three hybrid passers and removes every nucleonic and hyperonic exclusive J0740+6620 failure, so the only remaining nucleonic exactly-one failure is the one J0437−4715 model. The hyperonic family then has no exactly-one failure. The hybrid exclusive winner stays J0437−4715, at 5 rather than 6.
3. Five hyperonic tables are scored. The hyperonic exclusive result is one J0740+6620 failure. Say the count. Do not turn it into a fraction of hyperonic matter or a posterior odds.
4. Fifty-three tables are rejected as non-monotonic or acausal, and CompOSE 369 does not converge. Family conclusions are about the 55 scored tables. Do not guess how a rejected table would have scored.
5. The solver tolerances in Section II are \(3.86\times 10^{-3}\,M_\odot\) in \(M_{\mathrm{TOV}}\), \(0.029\,\mathrm{km}\) in \(R_{1.4}\), and \(0.033\,\mathrm{km}\) in \(R(M_{\max})\), from SLy4 and APR against `eos.mr`. \(\Lambda_{1.4}\) was not checked against a published \(\Lambda_{1.4}\). The tolerances sit inside the observational windows; they do not validate the tidal cut.
6. Each NICER window is an equatorial radius at the observed spin. The cut compares it with the nonrotating circumferential radius. No spin correction was applied, and none is computed here.
7. Tables without an outer crust receive one SLy crust. That choice was not repeated with a second crust.
8. The gap \(0.1\) was fixed before scoring and was not swapped. \(n_{\rm split}\) was not recomputed under the three swaps.
9. The three passers are three \((g_V,H)\) variants of QHC21T. A passer count of three is three labeled tables from one crossover construction.

Close with the questions this design leaves open, each one specific: a spin correction or a second crust could move a model across a radius window; a joint posterior over the 55 tables was not computed; Jacobi’s nucleonic prior cannot host the hybrid passers, and this catalog’s hard cuts do not replace that prior. Those sentences set up Section V. They are not a second results section.

## What not to do

- Do not rewrite Sections I–III.
- Do not add HESS J1731−347, \(\tilde{\Lambda}\), J0030+0451, or J0614−3329 as a cut.
- Do not report a posterior weight, a Bayes factor, or a new pass count.
- Do not say the data exclude hyperons or a first-order quark transition. Jacobi’s functional omits them by construction. This catalog finds zero hyperonic baseline passers and three hybrid baseline passers under the four hard cuts.
- Do not equate \(n_{\rm split}\) with the QHC21 crossover or with Rutherford’s \(1.5n_0\) matching density.
- Do not cite the style-paper posteriors.
