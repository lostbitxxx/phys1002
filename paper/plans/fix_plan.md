# Fix plan

Apply this after Sections II–IV. Do not edit the Section I prose in `paper/introduction.tex`. Do not change a locked count, cut, or \(n_{\rm split}\). Do not recompute the split. Do not change the leave-one-out table or the two swap tables.

The score file is `results/scores.csv`. The stored gap is in `results/step7_swaps.txt`: `gap 0.271423` at \(n/n_0=2.15\).

## 1. Abstract only

Replace the three-sentence abstract at the top of `paper/introduction.tex`. Leave the Section I text under `\maketitle` as it is.

The new abstract is one citation-free paragraph:

Of 109 cold CompOSE tables, 55 can be scored. Three hybrid tables, three parameter variants of QHC21, pass all four baseline cuts. No scored nucleonic or hyperonic table passes. Inside each family, the cut that rejects the most models while the other three are passed is the J0740+6620 window for nucleonic matter (4) and hyperonic matter (1), and the J0437−4715 window for hybrid matter (6). The predeclared split density is \(n_{\rm split}/n_0=2.15\), below the central density of each \(1.4\,M_\odot\) passer.

## 2. Section II

Add two sentences. Keep the splice rule as the rule.

- `crust_attached` is false for all 109 kept tables, so the SLy splice did not alter the catalog that was scored.
- CompOSE 327, `DDFGOS(APR)`, and CompOSE 328, `APR(APR) unified crust`, are rejected as acausal and are not among the 55. The APR row in the validation table is a separate file, `data/compose/APR`, compared with that file’s `eos.mr`. Do not identify that row with 327 or 328. \(\Lambda_{1.4}\) was computed for the SLy4 and APR validation files and was not compared with a published \(\Lambda_{1.4}\).

Leave the tolerance numbers as they are.

Wording, in Section II only:

- Keep “Inclusion was fixed before scoring.” Delete only the gap pair “The gap was fixed before the run. It is not taken from a posterior.” The gap \(0.1\) is already called predeclared in the sentence above. Keep the opening sentence that the definitions were fixed before any table was scored.
- Delete the \(R_{\mathrm{eq}}<16\,\mathrm{km}\) sentence and the printed \(1.95\,M_\odot\) sentence, including “is not the cut” and “is not the 90% edge.” The adopted edges \(11.79\)–\(15.01\,\mathrm{km}\) and \(1.96990746\,M_\odot\) stay. Keep the Romani sentence that \(M_{\max}>2.19\,M_\odot\) is not the \(2.18\,M_\odot\) floor.
- Replace “does the most exclusive rejecting work” with “rejects the largest number of models that pass the other three.”

Do not make these wording cuts in Section I.

## 3. Section III

Do not change the leave-one-out table or the two swap tables.

Under the leave-one-out table, add the residual count. Eight nucleonic models and two hybrid models fail at least one cut and sit in neither an exclusive column nor the overlap column. The three hybrid passers stay in the “all four” column and are not part of those two. Five of the eight nucleonic models are inside the high-mass-only group of 15. They are `BBB(BHF-BBB2)`, `GMSR(LNS5)`, `GMSR(BSK14)`, `VGBCMR(D1MStar)`, and `ABHT(QMC-RMF1)`. The other three nucleonic models are in neither pressure group: `GPPVA(TW)`, `PCGS(PCSB2)`, and `VGBCMR(D1M)`. The two hybrid models are `BFH(QHC19-A)`, which fails the mass floor and J0740 and is inside the group of 15, and `JJ(VQCD(APR)), soft`, which fails J0437 and J0740 and is in neither pressure group.

`GPPVA(TW)` is the score-file model `GPPVA(TW) NS unified inner crust-core`, CompOSE 219. It is not `XMLSLZ(TW99)`. `VGBCMR(D1M)` is CompOSE 255. It is not `VGBCMR(D1MStar)`. The intermediate and stiff `JJ(VQCD(APR))` tables fail only J0437. Do not put them in this sentence.

At the start of the split-density subsection, give the family mix. The low-mass-only group of 22 is 16 nucleonic and 6 hybrid. The high-mass-only group of 15 is 9 nucleonic, 5 hybrid, and 1 hyperonic. This 22 is not the nucleonic overlap of 22. At \(n/n_0=2.15\), the low-mass-only median \(\log_{10} P\) is higher by the stored gap \(0.271423\). Display that gap as \(0.271\) only if the sentence says it is rounded to three decimal places. Do not print the two median values.

In the central-density table, round to three decimal places: \(0.430\), \(0.446\), \(0.441\) and \(0.669\), \(0.621\), \(0.575\), in \(\mathrm{fm}^{-3}\). Delete “copied from the score file.” Say the rounding in the caption. Leave the full values in `results/scores.csv`.

## 4. Mass–radius figure

In `solver/make_figures.py`, the J0740 segment uses `#D55E00`, which reads as the same orange as the hyperonic curves (`#E69F00`). Change that segment only. Leave `GROUP_COLOR` and the family colors alone. Use a color distinct from blue `#0072B2`, orange `#E69F00`, green `#009E73`, black, and the J0437 pink `#CC79A7`. Regenerate `results/figures/mass_radius.pdf` and `.png`. Update the caption in `paper/section_III.tex` so it no longer says the J0740 segment is orange.

## 5. Rewrite Section IV

Replace `paper/section_IV.tex`. Rename the subsections to “Comparison with parameterized inferences,” “The split density,” and “Uncertainties.” Delete the second copy of the passer counts, the swap tables, the rounded central densities, the repeated Rutherford and Jacobi intervals, and the “different object” sentences. Do not repeat the residual list from Section III.

Comparison subsection:

- Of the four nucleonic models that fail only the J0740 window, `RG(SLY4)` at \(2.050\,M_\odot\) and `ABHT(QMC-RMF2)` at \(2.037\,M_\odot\) have no star at \(2.073\,M_\odot\). `ABHT(QMC-RMF3)` at \(11.41\,\mathrm{km}\) and `XMLSLZ(TW99)` at \(10.78\,\mathrm{km}\) lie below \(11.61\,\mathrm{km}\). The masses are the score-file values rounded to three decimal places, and the radii are rounded to two decimal places. Say which rounding is which. Do not call both “three digits.” `XMLSLZ(TW99)` is not `GPPVA(TW)`.
- The one hyperonic exclusive failure, `R(DD2YDelta)` at \(2.052\,M_\odot\), has no radius at \(2.073\,M_\odot\).
- Of the four hybrid exclusive J0740 failures, one has no star at \(2.073\,M_\odot\) (`BFH(QHC19-B)`) and three lie below \(11.61\,\mathrm{km}\) (`BFH(QHC19-C)`, `BFH(QHC19-D)`, `KBH(QHC21_AT)`).
- An exclusive failure of the Fonseca floor cannot occur on the baseline. Passing the Salmi window already requires \(M_{\rm TOV}\ge 2.073\,M_\odot\). The zero in that column is the window arithmetic. The zero in the tidal column is a count.
- The three passers are QHC21T at \((g_V,H)=(1.00,1.52)\), \((1.10,1.55)\), and \((1.20,1.57)\). QHC21 A–D fail only J0437. `KBH(QHC21_AT)` fails only the J0740 window. The scored QHC19 tables fail on the high-mass side. `BFH(QHC19-A)` fails both the mass floor and J0740, so do not write that every QHC19 table fails only J0740.
- Rutherford and Jacobi stay one paragraph each. Keep the containment check: the passers’ \(R(1.418\,M_\odot)\) lies inside both Rutherford 95% intervals for \(R_{1.4}\) and inside the Jacobi 90% interval for \(R_{1.4}\), and their \(\Lambda_{1.4}\) and \(M_{\mathrm{TOV}}\) lie inside the Jacobi intervals, with each \(M_{\mathrm{TOV}}\) above the lower edge of both Rutherford maximum-mass intervals. Keep the statement that Jacobi’s prior cannot contain the hybrid passers. Do not reprint the intervals.

Split-density subsection: \(n_{\rm split}\) lies below \(n_c(1.4\,M_\odot)\) for every passer. The groups mix families, as stated in Section III. The low-mass-only median is higher by the stored gap. Do not identify \(2.15n_0\) with the QHC21 crossover or with Rutherford’s \(1.5n_0\) matching density. One sentence can place \(2.15n_0\) in the \(2\)–\(4n_0\) range where Kojo, Baym, and Hatsuda report a sound-speed peak, without equating the two.

Uncertainties: under the 90% redraw the hybrid winner changes from J0437 (6) to J0740 (2), and the nucleonic and hyperonic winners stay J0740. The same redraw raises the passer counts from 0 to 2 nucleonic and from 3 to 12 hybrid. The Dittmann swap leaves the exclusive counts and the passer counts unchanged. Under the J0952 floor, one nucleonic J0437 failure remains, no hyperonic exclusive failure remains, and neither the nucleonic nor the hyperonic family gains a passer. The hybrid passer count stays at three. Five hyperonic tables are scored. Fifty-three tables are rejected and CompOSE 369 does not converge. State the solver tolerances and that \(\Lambda_{1.4}\) was not compared with a published value. State that the NICER windows are equatorial radii at the observed spin. Do not list the SLy splice as something that might still move a model in this run.

## 6. Section V

New file `paper/section_V.tex`, input after Section IV. One paragraph per question, then one sentence for the two open items. No new cut.

- Which models pass: three hybrid QHC21 variants pass the baseline, and no scored nucleonic or hyperonic table passes. The limit on that answer is the common 90% redraw, which changes the passer counts from 0 to 2 nucleonic and from 3 to 12 hybrid. The Dittmann swap leaves those counts as in the baseline. The J0952 floor keeps the three hybrid passers.
- Which single cut rejects the most models that pass the other three: J0740+6620 for nucleonic matter (4) and hyperonic matter (1), and J0437−4715 for hybrid matter (6). The J0740 winner mixes missing stars with radii below \(11.61\,\mathrm{km}\). Under the 90% redraw the hybrid winner changes from J0437 to J0740, and the nucleonic and hyperonic winners stay J0740. Under the J0952 floor, one nucleonic J0437 failure remains and no hyperonic exclusive failure remains.
- Where \(n_{\rm split}\) sits: \(n_{\rm split}/n_0=2.15\) lies below \(n_c(1.4\,M_\odot)\) for every passer. The two groups mix families, and the low-mass-only median is the higher one by the stored gap.

End with the spin correction and a published \(\Lambda_{1.4}\) check as the two open items. Do not add the crust.

## 7. Front matter and the Typel title

- Byline: `\author{KWAN Yuen Ting}` and `\affiliation{21179270}`, without brackets. Delete the placeholder comment.
- Add an unnumbered data-availability paragraph. Point it at the catalog, the solver, and `results/scores.csv`. Do not invent a repository URL.
- In the Typel et al. bibliography entry, take `compose.obspm.fr` off the title. Leave the family-3 URL in Section II.

## What stays

Section I. The four baseline windows. The SLy/APR tolerance numbers. The validation rows. The counts 109, 55, 53, 1, and the family splits 35/5/15. The leave-one-out table and both swap tables. \(n_{\rm split}/n_0=2.15\) and \(n_{\rm split}=0.344\,\mathrm{fm}^{-3}\). The Choudhury Zenodo DOI and the Douchin and Haensel Table 3 citation.
