# Plan for Section II (Methods)

Write **II.A–II.F** only. Do not edit `paper/introduction.tex`.

Style: tone, sentence structure, and technical detail of the three papers in `writing-style/` (Li, Sedrakian, and Alford, arXiv:1911.00276; Ferreira et al., arXiv:2105.06239; Miao et al., arXiv:2402.02799). Full sentences, numbered equations, numeric citations, a short table where a list of windows would otherwise read like a protocol.

Scientific source of truth, in this order: `protocol.md`, `AGENTS.md`, `catalog/compose_inclusion.md`, `solver/`, `results/step5_sly_apr.txt`, `results/step7_swaps.txt`. Cuts, catalog rules, the gap 0.1, and the stored 90% edges stay exactly as computed. Section II defines the test. It does not report pass counts, \(n_{\rm split}\), or how the swaps change the counts. Those belong in Section III.

Section I already states many of the same windows. Section II restates them as the formal method. The numbers must match Section I and `protocol.md`. Do not add a second interval, a Gaussian fill, or a rotation correction.

## II.A Catalog and families

Write:

1. Source: CompOSE family 3, cold neutron-star equations of state, one published table per named variant. Variants are not collapsed (QHC19-A and QHC19-B stay separate).
2. Frozen before scoring: keep a table only if \(n_{\max}\ge 1.2\,\mathrm{fm}^{-3}\).
3. If the same model has a core-only table and a crust or unified-crust table, keep the crust table. State the name-matching rule in one sentence or point to Appendix B; do not invent a new match.
4. Families from the CompOSE particle class: nucleonic; hyperons or hyperons plus \(\Delta\) resonances → hyperonic; quark–hadron → hybrid. Exception: DS(CMF)-2, -4, and -6 with crust (IDs 189, 191, 193) are nucleonic because the particle code is \(npeN\). Cite the original papers printed on those three CompOSE pages. Do not invent the citation.
5. Construction result, not a physics score: 109 tables kept (74 nucleonic, 11 hyperonic, 24 hybrid); 21 dropped as crustless twins; 31 dropped because \(n_{\max}<1.2\,\mathrm{fm}^{-3}\). Point to Appendix B for keys, names, families, and each model’s original paper.
6. Crust splice when the kept table has no outer crust: the SLy fit of Haensel and Potekhin (2004), from \(10^{6}\,\mathrm{g}\,\mathrm{cm}^{-3}\) to the bottom of the Douchin and Haensel (2001) inner crust. Keep a crust row only when both density and pressure lie below the first core row.
7. After the splice, reject a table if pressure or energy density is non-monotonic, or if \(c_s^2=\mathrm{d}P/\mathrm{d}\varepsilon>1\) on any segment. The code treats a relative drop smaller than \(10^{-8}\) as a flat step and collapses it; a larger drop is non-monotonic. Say that if the rejection rule is described.

Do not write which models pass NICER or GW170817. Do not cite Rutherford or Jacobi.

References: Typel, Oertel, and Klähn, Phys. Part. Nucl. **46**, 633 (2015), [arXiv:1307.5715](https://arxiv.org/abs/1307.5715); updated manual [arXiv:2203.03209](https://arxiv.org/abs/2203.03209); Haensel and Potekhin, A&A **428**, 191 (2004), [arXiv:astro-ph/0408324](https://arxiv.org/abs/astro-ph/0408324); Douchin and Haensel, A&A **380**, 151 (2001), [arXiv:astro-ph/0111092](https://arxiv.org/abs/astro-ph/0111092); family list [compose.obspm.fr/table/fam/3](https://compose.obspm.fr/table/fam/3); per-model pages `https://compose.obspm.fr/eos/<id>`.

## II.B Stellar-structure solver

Write:

1. One nonrotating integrator for every table. Tolman–Oppenheimer–Volkoff for \(m(r)\) and \(P(r)\). The same integration carries the \(\ell=2\) tidal function \(y(r)\), converted to \(k_2\) and \(\Lambda=2k_2/(3C^5)\).
2. Quantities used later: \(M_{\mathrm{TOV}}\), circumferential \(R(M)\), \(\Lambda_{1.4}\), \(n_c(1.4\,M_\odot)\), \(n_c(2.07\,M_\odot)\). No spin correction. A star is discarded if the integration does not reach the table surface.
3. Interpolation is log–log in \(P\) and \(\varepsilon\). Display the structure and \(y\) equations, or cite them and give the \(k_2(C,y)\) formula that the code uses. Use the corrected Hinderer formula (2009 erratum, Eq. 23), not the uncorrected 2008 Eq. (23).
4. One sentence: NICER quotes an equatorial radius at the observed spin; the cut compares that window to this static circumferential radius at the quoted median mass.

Do not put the SLy/APR differences here. Do not put the observational windows here.

References: Tolman, Phys. Rev. **55**, 364 (1939), [doi:10.1103/PhysRev.55.364](https://doi.org/10.1103/PhysRev.55.364); Oppenheimer and Volkoff, Phys. Rev. **55**, 374 (1939), [doi:10.1103/PhysRev.55.374](https://doi.org/10.1103/PhysRev.55.374); Hinderer, ApJ **677**, 1216 (2008), [arXiv:0711.2420](https://arxiv.org/abs/0711.2420), with erratum ApJ **697**, 964 (2009); Hinderer, Lackey, Lang, and Read, Phys. Rev. D **81**, 123016 (2010), [arXiv:0911.3535](https://arxiv.org/abs/0911.3535).

## II.C Validation

Write the comparison of the same code path on CompOSE SLy4 and APR against each file’s `eos.mr`. Differences are solver minus that table (`results/step5_sly_apr.txt`):

| Model | Quantity | Solver | CompOSE `eos.mr` | Difference |
| --- | --- | --- | --- | --- |
| SLy4 | \(M_{\mathrm{TOV}}\) | 2.049841 | 2.052280 | \(-2.44\times 10^{-3}\,M_\odot\) |
| SLy4 | \(R_{1.4}\) | 11.685885 km | 11.700079 km | \(-0.014\) km |
| SLy4 | \(R(M_{\max})\) | 9.974701 km | 10.008100 km | \(-0.033\) km |
| APR | \(M_{\mathrm{TOV}}\) | 2.188517 | 2.192374 | \(-3.86\times 10^{-3}\,M_\odot\) |
| APR | \(R_{1.4}\) | 11.337679 km | 11.366286 km | \(-0.029\) km |
| APR | \(R(M_{\max})\) | 9.927368 km | 9.948600 km | \(-0.021\) km |

The stated tolerances are the largest absolute differences: \(3.86\times 10^{-3}\,M_\odot\) in \(M_{\mathrm{TOV}}\), \(0.029\) km in \(R_{1.4}\), and \(0.033\) km in \(R(M_{\max})\). \(\Lambda_{1.4}\) is not in either `eos.mr` table (SLy’s sheet lists a binary tidal number at \(q=0.8\); APR leaves \(\Lambda(1.4)\) empty). Do not use those as the \(\Lambda\) check, and do not cite an external \(\Lambda_{1.4}\) as the validation.

State that these mass and radius differences are smaller than the mass-floor step and the NICER windows defined in II.D. Put the full rows in Appendix A if the main text only quotes the tolerances.

References: CompOSE (II.A); Douchin and Haensel (2001) for SLy4; Akmal, Pandharipande, and Ravenhall, Phys. Rev. C **58**, 1804 (1998), [arXiv:nucl-th/9804027](https://arxiv.org/abs/nucl-th/9804027).

## II.D Baseline cuts

One paragraph of common rules, then the four windows. A model passes the baseline only if it passes all four. Endpoints are included. The radius is the nonrotating circumferential radius. If \(M_{\mathrm{TOV}}\) lies below the test mass, the model fails that radius cut.

| Cut | Pass if | Source, unchanged |
| --- | --- | --- |
| Tidal | \(\Lambda_{1.4}\in[70,580]\) | Abbott et al., Phys. Rev. Lett. **121**, 161101 (2018). The 90% interval \(\Lambda_{1.4}=190^{+390}_{-120}\) from the linear expansion about \(1.4\,M_\odot\). That paper’s parameterized radius is not used. [arXiv:1805.11581](https://arxiv.org/abs/1805.11581) |
| Mass | \(M_{\mathrm{TOV}}\ge 2.01\,M_\odot\) | Fonseca et al., ApJL **915**, L12 (2021). Model-averaged \(m_p=2.08^{+0.07}_{-0.07}\,M_\odot\) at 68.3% credibility. \(2.01\,M_\odot\) is the \(1\sigma\) lower edge. [arXiv:2104.00880](https://arxiv.org/abs/2104.00880) |
| J0437−4715 | \(R(1.418\,M_\odot)\in[10.73,12.31]\) km | Choudhury et al., ApJL **971**, L20 (2024), headline CST+PDT, 16th–84th: \(M=1.418\pm 0.037\,M_\odot\), \(R_{\mathrm{eq}}=11.36^{+0.95}_{-0.63}\) km. [arXiv:2407.06789](https://arxiv.org/abs/2407.06789) |
| J0740+6620 | \(R(2.073\,M_\odot)\in[11.61,13.77]\) km | Salmi et al., ApJ **974**, 294 (2024), joint NICER and XMM-Newton headline, 16th–84th: \(M=2.073\pm 0.069\,M_\odot\), \(R_{\mathrm{eq}}=12.49^{+1.28}_{-0.88}\) km, spin period \(P=2.8857\) ms, Oblate Schwarzschild. [arXiv:2406.14466](https://arxiv.org/abs/2406.14466) |

Do not cite Dittmann, Romani, or an earlier J0740 analysis in this subsection.

## II.E Leave-one-out and \(n_{\rm split}\)

Definitions only. No counts and no value of \(n_{\rm split}\).

1. Leave-one-out is counted inside each family: models that fail exactly one cut and pass the other three. Also count the overlap of J0437 failures and GW170817 failures.
2. Low-mass-only: fail J0437 or the tidal cut, and pass the mass floor and J0740.
3. High-mass-only: fail the mass floor or J0740, and pass J0437 and the tidal cut.
4. After the common crust is attached, \(n_0=0.16\,\mathrm{fm}^{-3}\) and pressure is \(\log_{10}(P/\mathrm{dyn}\,\mathrm{cm}^{-2})\). Interpolate in density. Do not extrapolate.
5. Grid \(n/n_0=0.05,0.10,\ldots\). At each point use only models in that group that reach it. \(n_{\rm split}\) is the lowest grid value where the absolute difference of the two median \(\log_{10} P\) values is at least 0.1 and the two closed ranges are disjoint.
6. The comparison, stated here and evaluated in III.C, is to the central densities at \(1.4\,M_\odot\) and \(2.07\,M_\odot\) of the models that pass every cut.
7. If either group is empty, or no grid point qualifies, \(n_{\rm split}\) is undefined.
8. The gap 0.1 was fixed before scoring. It is not taken from a posterior. Do not cite Rutherford or Jacobi as the source of this diagnostic.

No new references. Name the cuts as in II.D.

## II.F Sensitivity swaps

Each swap changes one baseline rule. Catalog, crust, solver, and the other cuts stay fixed. Report the rule here. Report the changed counts in III.D.

1. Dittmann et al., ApJ **974**, 295 (2024), [arXiv:2406.14467](https://arxiv.org/abs/2406.14467), replaces the Salmi J0740 radius cut. Use the unbounded joint NICER and XMM-Newton fully ionized hydrogen headline, \(R_{\mathrm{eq}}=12.92^{+2.09}_{-1.13}\) km at 68% credibility, so 11.79–15.01 km, at \(2.08\,M_\odot\). That mass is the median of the radio-timing prior, not the Table 7 posterior median \(2.066\,M_\odot\). Do not use the tighter \(R_{\mathrm{eq}}<16\) km comparison window.
2. Common 90% level. The tidal interval stays 70–580. Salmi’s printed 90% radius \(12.49^{+2.26}_{-1.34}\) km makes the J0740 window 11.15–14.75 km at the same mass, \(2.073\,M_\odot\). Fonseca’s printed 95.4% lower bound \(1.95\,M_\odot\) is not the 90% edge. Choudhury et al. do not print a 90% radius. The mass edge is the 5th percentile of the Fonseca model-averaged mass posterior, \(1.96990746\,M_\odot\), from Zenodo [10.5281/zenodo.4773599](https://doi.org/10.5281/zenodo.4773599), file `gridPDFs.J0740+6620.ModelAveraged.npz`. The J0437 radius edges are the 5th and 95th percentiles of the headline equal-weight radius samples, 10.3737329 km and 12.9773269 km (\(N=218553\)), from Zenodo [10.5281/zenodo.12703175](https://doi.org/10.5281/zenodo.12703175). These are linear quantiles, not a Gaussian. Round only for display, and say the rounding.
3. Romani et al., ApJL **934**, L17 (2022), [arXiv:2207.05124](https://arxiv.org/abs/2207.05124). The model must also satisfy \(M_{\mathrm{TOV}}\ge 2.18\,M_\odot\), the \(1\sigma\) lower edge of the adopted trimmed mass \(M_{\mathrm{NS}}=2.35\pm 0.17\,M_\odot\) for PSR J0952−0607. The multi-pulsar bound \(M_{\max}>2.19\,M_\odot\) in that paper is not this floor.

## What not to do

- Do not rewrite Section I.
- Do not put survivor counts, leave-one-out winners, or the location of \(n_{\rm split}\) in Section II.
- Do not change a window, a family label, the gap, or the test masses.
- Do not import HESS J1731−347, \(\tilde{\Lambda}(q)\), or a Bayesian posterior from the style PDFs.
- Every printed number must be traceable to `protocol.md`, the cited paper, the named Zenodo file, or `results/step5_sly_apr.txt`.
