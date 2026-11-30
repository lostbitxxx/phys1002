# Plan for Section III (Results)

Write **III.A–III.D** only. Do not edit Section I or `paper/section_II.tex`.

Style: tone, sentence structure, and technical detail of the three papers in `writing-style/` (Li, Sedrakian, and Alford, arXiv:1911.00276; Ferreira et al., arXiv:2105.06239; Miao et al., arXiv:2402.02799). State the count, then what it means for the question. Use one table for the family counts and the three existing figures. Captions must name the quantity, the unit, and the cut.

Every number below is already computed. Copy it from the named file. Do not recompute a window, do not Gaussian-fill, and do not add a model that is not in `results/scores.csv`.

Sources, in this order:

- `results/leave_one_out.txt` — baseline family counts
- `results/step7_swaps.txt` — swaps and \(n_{\rm split}\)
- `results/scores.csv` — one row per kept table
- `results/rejection_table.csv` — 53 rejected tables plus the one failed integration
- `results/figures/captions.txt` and `results/figures/checks.txt` — figure contents
- Figures: `results/figures/mass_radius.pdf`, `tidal.pdf`, `pressure_density.pdf`

`verified_id 69` in `leave_one_out.txt` is the identifier used for one recomputation check. It is not a count of models. Do not write that 69 tables were scored.

\(n_{\rm split}\) was evaluated once, on the baseline exclusive groups. It was not recomputed under the swaps. Do not invent a swapped split density.

## III.A Catalog outcomes

The kept catalog has 109 tables. After the crust splice:

| Outcome | Nucleonic | Hyperonic | Hybrid | Total |
| --- | --- | --- | --- | --- |
| Scored | 35 | 5 | 15 | 55 |
| Rejected before the cuts | 39 | 6 | 8 | 53 |
| Integration failed | 0 | 0 | 1 | 1 |
| Kept | 74 | 11 | 24 | 109 |

Of the 53 rejected tables, 24 are acausal only, 14 are non-monotonic only, and 15 are both. The failed integration is CompOSE 369, MAGMNO(PT05_Model5), hybrid: the sequence has fewer than four converged stars. It is neither non-monotonic nor acausal. Rejected and failed tables are not in the leave-one-out counts.

Of the 55 scored models, three pass all four baseline cuts, all hybrid: CompOSE 237 KBH(QHC21_BT), 238 KBH(QHC21_CT), and 239 KBH(QHC21_DT). Nucleonic and hyperonic baseline passers are zero.

Point to the mass–radius figure (55 sequences; black curves are the three passers; segments are the J0437 window at \(1.418\,M_\odot\) and the J0740 window at \(2.073\,M_\odot\); the horizontal line is \(M_{\mathrm{TOV}}=2.01\,M_\odot\)) and the tidal figure (55 points of \(\Lambda_{1.4}\) against \(M_{\mathrm{TOV}}\); the band is 70–580; no scored model lacks \(\Lambda_{1.4}\)).

The 54-row rejection list belongs in the appendix, not as a prose inventory in this subsection.

## III.B Leave-one-out

Use the baseline block in `results/leave_one_out.txt`. A count is models that fail that one cut and pass the other three. The overlap is models that fail both J0437 and the tidal cut, whatever the other two cuts do.

| Family | Scored | Pass all four | Only tidal | Only mass | Only J0437 | Only J0740 | Both J0437 and tidal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nucleonic | 35 | 0 | 0 | 0 | 1 | 4 | 22 |
| Hyperonic | 5 | 0 | 0 | 0 | 0 | 1 | 4 |
| Hybrid | 15 | 3 | 0 | 0 | 6 | 4 | 0 |

The single cut that rejects the most models passing the other three is:

- Nucleonic: the J0740+6620 radius cut, 4 models. The only other exclusive failure is one J0437 failure.
- Hyperonic: the J0740+6620 radius cut, 1 model. Every other exclusive count is zero.
- Hybrid: the J0437\(-\)4715 radius cut, 6 models, against 4 exclusive J0740 failures.

No scored model in any family fails only the tidal cut or only the mass floor. The J0437 and tidal failures overlap for 22 nucleonic models and 4 hyperonic models. No hybrid model fails both of those cuts.

## III.C Split density

Baseline exclusive groups, from `results/step7_swaps.txt`: 22 low-mass-only models and 15 high-mass-only models.

\(n_{\rm split}/n_0=2.15\), so \(n_{\rm split}=0.344\,\mathrm{fm}^{-3}\) with \(n_0=0.16\,\mathrm{fm}^{-3}\). At that grid point the absolute median gap in \(\log_{10}(P/\mathrm{dyn}\,\mathrm{cm}^{-2})\) is 0.271423, the two pressure ranges are disjoint, and both groups still contribute (22 and 15). The previous grid point, \(n/n_0=2.10\), has a gap of 0.269773, but the ranges are not disjoint, so it does not qualify. That is why 2.15 is the lowest qualifying point.

Compare that density with the central densities of the three full passers:

| CompOSE | Name | \(n_c(1.4\,M_\odot)\) | \(n_c(2.07\,M_\odot)\) |
| --- | --- | --- | --- |
| 237 | KBH(QHC21_BT) | \(0.429692493\,\mathrm{fm}^{-3}\) | \(0.668926726\,\mathrm{fm}^{-3}\) |
| 238 | KBH(QHC21_CT) | \(0.446049710\,\mathrm{fm}^{-3}\) | \(0.621414754\,\mathrm{fm}^{-3}\) |
| 239 | KBH(QHC21_DT) | \(0.441247734\,\mathrm{fm}^{-3}\) | \(0.575385141\,\mathrm{fm}^{-3}\) |

For every passer, \(n_{\rm split}\) lies below \(n_c(1.4\,M_\odot)\). It does not lie between \(n_c(1.4\,M_\odot)\) and \(n_c(2.07\,M_\odot)\). The stored location label is “below the 1.4 density,” and the file says all three passers agree.

The pressure figure shows the 22 and 15 curves, the dashed line at \(n/n_0=2.15\), and the passers’ central densities at \(1.4\,M_\odot\) and \(2.07\,M_\odot\).

If a displayed density is rounded, say the rounding. The comparison itself must stay “below \(n_c(1.4)\)” for all three passers.

## III.D Sensitivity

Each block is the same columns as III.B, from `results/step7_swaps.txt`. State what changed relative to the baseline table. Do not recompute \(n_{\rm split}\).

**Dittmann in place of Salmi.** The family counts are identical to the baseline, including three hybrid passers and the same exclusive-cut winners. The J0740 bit changes for CompOSE 220, 284, 285, and 337. Those four already fail both J0437 and the tidal cut, so the exactly-one counts do not change.

**Common 90% level.**

| Family | Pass all four | Only tidal | Only mass | Only J0437 | Only J0740 | Both J0437 and tidal |
| --- | --- | --- | --- | --- | --- | --- |
| Nucleonic | 2 | 0 | 0 | 0 | 7 | 21 |
| Hyperonic | 0 | 0 | 0 | 0 | 1 | 4 |
| Hybrid | 12 | 0 | 0 | 0 | 2 | 0 |

Scored totals stay 35, 5, and 15. Nucleonic passers rise from 0 to 2. Hybrid passers rise from 3 to 12. The nucleonic exclusive J0437 count falls from 1 to 0, and the nucleonic exclusive J0740 count rises from 4 to 7. The hybrid exclusive J0437 count falls from 6 to 0. Hyperonic counts are unchanged. Under this swap the largest exclusive count is still J0740 in the nucleonic family (7) and in the hyperonic family (1). In the hybrid family the largest exclusive count is J0740 (2); the baseline winner, exclusive J0437, is zero.

**J0952\(-\)0607 added, \(M_{\mathrm{TOV}}\ge 2.18\,M_\odot\) as well as \(2.01\,M_\odot\).**

| Family | Pass all four | Only tidal | Only mass | Only J0437 | Only J0740 | Both J0437 and tidal |
| --- | --- | --- | --- | --- | --- | --- |
| Nucleonic | 0 | 0 | 0 | 1 | 0 | 22 |
| Hyperonic | 0 | 0 | 0 | 0 | 0 | 4 |
| Hybrid | 3 | 0 | 0 | 5 | 2 | 0 |

The three hybrid passers remain. Exclusive J0740 failures fall from 4 to 0 (nucleonic), from 1 to 0 (hyperonic), and from 4 to 2 (hybrid). Exclusive J0437 failures in the hybrid family fall from 6 to 5. The nucleonic exclusive winner becomes the one J0437 failure. The hyperonic family has no exactly-one failure. The hybrid exclusive winner remains J0437, now 5 rather than 6.

## What not to do

- Do not rewrite Section I or Section II.
- Do not change Table 3 of Douchin and Haensel, the crust-bottom density, or the Choudhury Zenodo DOI `10.5281/zenodo.12703175`.
- Do not report a swapped \(n_{\rm split}\).
- Do not treat `verified_id 69` as a sample size.
- Do not import HESS J1731\(-\)347, \(\tilde{\Lambda}(q)\), or a posterior from the style papers.
- Do not compare with Rutherford et al. or Jacobi et al. in this section. That comparison is Section IV.
