# Cut protocol

Fixed before any model is scored. This page has no pass counts. A model passes the baseline if it passes the tidal cut, both NICER cuts, and the mass cut. Endpoints are included. The solver radius is the nonrotating circumferential radius. No rotation correction is applied. Each NICER test uses that radius at the median mass named below. If the maximum mass is below that median, the model fails the test.

## Baseline

Tidal. Abbott et al., Phys. Rev. Lett. 121, 161101 (2018). Pass if \(\Lambda_{1.4}\) is inside 70–580. That is the 90% interval \(\Lambda_{1.4}=190^{+390}_{-120}\) from the linear expansion about \(1.4\,M_\odot\). The radius constraint in that paper is not used.

Mass. Fonseca et al., ApJL 915, L12 (2021). The model-averaged mass is \(m_p=2.08^{+0.07}_{-0.07}\,M_\odot\) at 68.3% credibility. Pass if \(M_{\rm TOV}\ge 2.01\,M_\odot\).

J0437−4715. Choudhury et al., ApJL 971, L20 (2024), headline CST+PDT result. The quoted level is the central 68% interval, the 16th to 84th percentiles: \(M=1.418\pm 0.037\,M_\odot\) and \(R_{\rm eq}=11.36^{+0.95}_{-0.63}\) km. Pass if the radius at \(1.418\,M_\odot\) is inside 10.73–12.31 km.

J0740+6620. Salmi et al., ApJ 974, 294 (2024), joint NICER and XMM-Newton headline. Same 16th-to-84th level: \(M=2.073\pm 0.069\,M_\odot\) and \(R_{\rm eq}=12.49^{+1.28}_{-0.88}\) km. Pass if the radius at \(2.073\,M_\odot\) is inside 11.61–13.77 km.

## Pressure gap

\(n_0=0.16\,\mathrm{fm}^{-3}\). Pressure is \(\log_{10}(P/\mathrm{dyn}\,\mathrm{cm}^{-2})\). The predeclared median gap is 0.1. This number is not taken from a posterior.

Low-mass-only models fail J0437 or the tidal cut and pass the mass floor and J0740. High-mass-only models fail the mass floor or J0740 and pass J0437 and the tidal cut. After the common crust is attached, interpolate \(\log_{10} P\) in density with no extrapolation. On the grid \(n/n_0=0.05,0.10,\ldots\), using only models in each group that reach that density, \(n_{\rm split}\) is the lowest grid value where the absolute difference of the two median \(\log_{10} P\) values is at least 0.1 and the two closed ranges are disjoint. If either group is empty, or no grid point qualifies, \(n_{\rm split}\) is undefined.

## Swaps

Each swap changes one rule. The other baseline rules stay as written.

1. Dittmann et al., ApJ 974, 295 (2024), replaces Salmi. Fully ionized hydrogen, NICER plus XMM-Newton. The headline 68% radius is \(12.92^{+2.09}_{-1.13}\) km, so 11.79–15.01 km. The test mass is \(2.08\,M_\odot\), the median of the radio-timing prior used in that paper. Table 7 lists a posterior median of \(2.066\,M_\odot\) for this fit. The difference is negligible, and the prior median is used for consistency with the stated prior.

2. Common 90% level. The tidal interval is already 90% and stays 70–580. Salmi prints the 90% radius \(12.49^{+2.26}_{-1.34}\) km, so the J0740 window becomes 11.15–14.75 km at the same mass, \(2.073\,M_\odot\). Fonseca et al. print a 95.4% lower bound of \(1.95\,M_\odot\); that bound is not the 90% edge. Choudhury et al. do not print a 90% radius. Those two 90% numbers are the 5th percentile of the Fonseca model-averaged mass posterior and the 5th and 95th percentiles of the Choudhury headline radius posterior. They are not filled by a Gaussian. They are read from those releases before this swap is scored.

3. Second mass floor. Romani et al., ApJL 934, L17 (2022), adopted trimmed fit \(M_{\rm NS}=2.35\pm 0.17\,M_\odot\). The model must also satisfy \(M_{\rm TOV}\ge 2.18\,M_\odot\). The multi-pulsar bound \(M_{\rm max}>2.19\,M_\odot\) in that paper is not this floor.
