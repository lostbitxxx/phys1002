# Leave-one-out exclusions of microphysical neutron-star equations of state by multi-messenger observations

KWAN Yuen Ting
21179270

## A. Scientific problem and contribution

The question was fixed before any table was scored. For a predeclared catalog of cold, beta-equilibrated microphysical equations of state, integrated with one solver, the paper asks three questions. Which models pass four baseline cuts? Which single cut rejects the most models that pass the other three, within each composition family? And does a predeclared split density, \(n_{\mathrm{split}}\), lie below the central density of a \(1.4\,M_\odot\) star or between that density and the central density of a \(2.07\,M_\odot\) star?

The scope is cold, beta-equilibrated CompOSE tables, one table per published model, labeled nucleonic, hyperonic, or hybrid, and scored with one solver. The four baseline cuts are the Abbott et al. (2018) tidal interval, the Choudhury et al. (2024) radius window, the Salmi et al. (2024) radius window, and the Fonseca et al. (2021) mass floor.

The contribution is the family leave-one-out and \(n_{\mathrm{split}}\) on that catalog. Rutherford et al. infer one continuous equation of state and assign no family label. Jacobi et al. reweight a nucleonic Skyrme prior, which cannot represent hybrid matter. Neither paper makes a leave-one-out count on one CompOSE catalog with one solver. The comparison in Section IV is that contrast. No further comparison was added.

## B. Target journal and length

The target is Physical Review D, Research Article. The current author guidelines are at https://journals.aps.org/prd/authors. Those guidelines state that a Research Article has no length limit. This note does not add a word count or a page cap of its own.

The representative articles, used for tone and structure and not for their posteriors or their windows, are the three PDFs in `writing-style/`:

- Li, Sedrakian, and Alford, arXiv:1911.00276
- Ferreira et al., arXiv:2105.06239
- Miao et al., arXiv:2402.02799

The proposed length was a Research Article on the order of those three papers, about 11–12 typeset pages, as recorded in `writing-style/README.md`. The final length is the compiled REVTeX preprint `paper/introduction.pdf`, 104 pages, including the figures, the tables, the references, and Appendix A. The main text is a Research Article. Appendix A is long because it pastes the stored reference field of each of the 109 kept tables.

## C. AI tools and prompts

Four tools were used.

- Gemini, for checking some data and the use of references.
- Cursor, for coding, for running the results, and for generating paragraphs.
- Grok, for brainstorming research topics and for criticizing the paragraphs.
- SciX, for the literature records of Abbott et al. (2018), Fonseca et al. (2021), Choudhury et al. (2024), Salmi et al. (2024), Dittmann et al. (2024), and the papers named in the model-list reference fields.

The prompts below are the ones typed in the Cursor session, in that wording, grouped by stage. Prompts typed in Gemini or Grok are not copied here, because their wording is not in this session. `ai-tools.md` is not a list of tools that were used. `note/scientific_revisions.md` records the Dittmann wording change. It is not a substitute for this prompt list.

### Catalog, cuts, and what stays locked

```text
Consider the requirements of this assignment format and the target journal target format of the research paper, what should be the structure of the paper, starting with Introduction, ...
```

```text
From each sections from IIA to IIF, plan the content and the references needed
```

```text
i have decided to not rewrite introduction, but for further writing:
Tell the agent:“When writing Sections II–V, match the tone, sentence structure, and level of technical detail of these three PRD papers:
Li, Sedrakian & Alford (arXiv:1911.00276)
Ferreira et al. (arXiv:2105.06239)
Miao et al. (arXiv:2402.02799)
Keep my locked content (cuts, counts, $n_{\rm split}$, catalog rules) exactly as computed. Only the writing style should follow those examples.”
```

```text
Plan approved. Start writing section II
```

```text
Feedback from verificatioin
1. Douchin & Haensel (2001) — arXiv:astro-ph/0111092 (A&A 380, 151)

- Table number mismatch (Conflicting): Your draft states "That bottom edge is the last inner-crust row used from their Table 3, $n = 7.5959 \times 10^{-2}\,\mathrm{fm}^{-3}$." In Douchin & Haensel (2001), Table 3 tabulates the core EoS (starting at $n_b \approx 0.08\,\mathrm{fm}^{-3}$), whereas the inner crust is tabulated in Table 2 (which ends at the crust–core transition $n_{\mathrm{edge}} = 0.076\,\mathrm{fm}^{-3}$). Change "Table 3" to "Table 2" (after confirming the exact last row of Table 2 in the published version).

2. Choudhury et al. (2024) — arXiv:2407.06789 (ApJL 971, L20)

- Zenodo DOI version check (Minor): The paper itself links to Zenodo record 10.5281/zenodo.10886504 (footnote 11, p. 5) for the posterior samples, whereas your verification log notes 10.5281/zenodo.12703175 (a newer Zenodo record/version for post_equal_weights.dat). Make sure the DOI in \cite{Choudhury:2024data} matches the exact Zenodo version you downloaded.

3. All Checked Papers (.bib Journal Metadata Reminder)

- Preprint vs. Published Journal Records: Because the PDFs opened in Chrome were arXiv preprints, double-check that every entry in your .bib file uses the published journal volume, page/article number, and DOI (rather than only the arXiv preprint ID), and that Hinderer (2008) (ApJ 677, 1216) and the Hinderer (2009) Erratum (ApJ 697, 964) are listed as two separate entries (\cite{Hinderer:2008,Hinderer:2009}).
```

```text
Keep it as it is. Write the plan for section III
```

### Sections II–V

```text
Plan approved. Proceed.
```

```text
Write the plan for Section IV
```

```text
Plan Approved. Proceed
```

### What the counts mean

```text
Feedback:
Keep every locked count, cut, and \(n_{\rm split}\). Change what the paper says those counts mean, and delete the second copy of them.

## 1. Rewrite Section IV so it interprets

Replace the restatement in `paper/section_IV.tex` with these points. Rename the subsections to “Comparison with parameterized inferences,” “The split density,” and “Uncertainties.”

- Of the four nucleonic models that fail only the J0740 window, two have no star at \(2.073\,M_\odot\) (SLy4 at \(2.050\,M_\odot\), QMC-RMF2 at \(2.037\,M_\odot\)) and two have radii below 11.61 km (QMC-RMF3 at 11.41 km, TW99 at 10.78 km). The one hyperonic exclusive failure, DD2Y\(\Delta\) at \(2.052\,M_\odot\), also has no radius there. Of the four hybrid exclusive J0740 failures, one has no star at \(2.073\,M_\odot\) and three lie below 11.61 km.
- An exclusive failure of the Fonseca floor cannot occur on the baseline. Passing the Salmi window already requires \(M_{\rm TOV}\ge 2.073\,M_\odot\). The zero in that column is the window arithmetic. The zero in the tidal column is not.
- The 22 nucleonic models that fail both J0437 and the tidal cut are not the low-mass-only group of 22. That group is 16 nucleonic and 6 hybrid. The high-mass-only group of 15 is 9 nucleonic, 5 hybrid, and 1 hyperonic. At \(n/n_0=2.15\), state which group’s median \(\log_{10} P\) is higher. `solver/step7.py` already computes both medians and then stores only the absolute gap. Report that sign. Do not recompute \(n_{\rm split}\).
- The three passers are QHC21T at \((g_V,H)=(1.00,1.52)\), \((1.10,1.55)\), and \((1.20,1.57)\). QHC21 A–D fail only J0437. QHC21_AT fails only the J0740 window. The QHC19 tables fail on the high-mass side.
- The Dittmann swap leaves the exclusive counts unchanged. The common 90% redraw moves the hybrid winner from J0437 (6) to J0740 (2) and raises the passer counts from 0 to 2 nucleonic and from 3 to 12 hybrid. The J0952 floor removes every nucleonic and hyperonic exclusive J0740 failure. The identity of the winning cut is stable only under the Dittmann swap.
- Rutherford and Jacobi stay one paragraph each. Keep the containment check and the statement that Jacobi’s prior cannot contain the hybrid passers. Delete the repeated intervals and the three “different object” sentences.

## 2. Add three sentences to Section III

Do not change Tables III–V.

- Under the leave-one-out table, say that eight nucleonic models and two hybrid models are in neither an exclusive column nor the overlap column. Five of those nucleonic models fail the mass floor and the J0740 window together.
- At the start of the split-density subsection, give the family mix of the 22 and the 15, and say that this 22 is not the nucleonic overlap of 22.
- In the caption of the central-density table, delete “copied from the score file.” Round that table to three digits. Leave the full values in `results/scores.csv`.

## 3. Add two sentences to Section II

- State that `crust_attached` is false for all 109 kept tables, so the SLy splice did not alter the catalog that was scored. Keep the splice rule as the rule. Stop listing it in the uncertainties as something that still might move a model in this run.
- State that CompOSE 327 and 328, the APR tables, are rejected as acausal and are not among the 55, and that the APR row in the validation table is a solver check made before that cut. Say that \(\Lambda_{1.4}\) was computed for SLy4 and APR and was not compared with a published \(\Lambda_{1.4}\).

Leave the tolerance numbers as they are.

## 4. Replace the abstract only

The abstract is the three-sentence draft at the top of `paper/introduction.tex`. Do not edit the Section I text under it. The new paragraph should be self-contained and citation-free, and it should report the results:

Of 109 cold CompOSE tables, 55 can be scored. Three hybrid tables, three parameter variants of QHC21, pass all four baseline cuts. No scored nucleonic or hyperonic table passes. Inside each family, the cut that rejects the most models while the other three are passed is the J0740+6620 window for nucleonic matter (4) and hyperonic matter (1), and the J0437−4715 window for hybrid matter (6). The predeclared split density is \(n_{\rm split}/n_0=2.15\), below the central density of each \(1.4\,M_\odot\) passer.

## 5. Strip the agent voice while doing 1–3

Delete second copies of the passer counts, the swap tables, and the rounded central densities. Delete “fixed before scoring” after its one use in Section II. Delete “is not taken from a posterior,” “is not the 90% edge,” “is not the cut,” and “is not this floor” wherever the adopted interval is already stated. Replace “does the most exclusive rejecting work” with “rejects the largest number of models that pass the other three.”

On the mass–radius figure, change the J0740 segment off orange so it is not the same color as the hyperonic curves.

## 6. Write Section V from the revised discussion

One paragraph per question. Answer with the baseline numbers, then the one limit that answer actually has: the J0740 winner mixes missing stars with radii below 11.61 km; that winner changes under the 90% redraw and disappears for nucleonic and hyperonic models under the J0952 floor; \(n_{\rm split}\) lies below \(n_c(1.4\,M_\odot)\) for every passer, on groups that mix families. End with the spin correction and a published \(\Lambda_{1.4}\) check as the two open items. Do not add a new cut.

Then fill the byline without brackets, point the data note at the catalog, the solver, and `results/scores.csv`, and take the repository URL off the Typel et al. title.

According to the feedback, decide which ones are good and which ones can be ignored
```

```text
- “TW,” “PCSB2,” and “D1M” cannot go in the paper under those short names. The models are GPPVA(TW), PCGS(PCSB2), and VGBCMR(D1M). GPPVA(TW) is not XMLSLZ(TW99), and VGBCMR(D1M) is not VGBCMR(D1MStar).
- Naming those three nucleonic models does not finish the residual sentence. The two hybrid models are BFH(QHC19-A), which fails the mass floor and J0740, and the soft JJ(VQCD(APR)) table, which fails J0437 and J0740.
- Five of the eight nucleonic models are inside the high-mass-only group of 15. The sentence should say that. The other three are in neither pressure group.
- “The low-mass-only median is higher” needs the stored gap in the same sentence: it is higher by the 0.271 already in results/step7_swaps.txt. Do not add two new median values.
- The Section V paragraph on which models pass still has to include the 90% passer change, from 0 to 2 nucleonic and from 3 to 12 hybrid. The swap bullet as written only keeps the changes in which cut wins.
Please check
```

```text
what do u think
- Do not tie the APR validation row to CompOSE 327 and 328. Those are two rejected catalog tables. The validation row is a separate file.
- Keep “Inclusion was fixed before scoring.” Delete only the gap pair about the run and the posterior.
- Keep the Romani sentence that Mmax⁡>2.19 M⊙M_{\max}>2.19\,M_\odotMmax​>2.19M⊙​ is not the 2.18 M⊙2.18\,M_\odot2.18M⊙​ floor. The Req<16 kmR_{\mathrm{eq}}<16\,\mathrm{km}Req​<16km and 1.95 M⊙1.95\,M_\odot1.95M⊙​ sentences can go.
- Masses are rounded to three decimal places, radii to two. Do not call both “three digits.”
- Under the 90% redraw, the hybrid winner changes from J0437 to J0740. The nucleonic and hyperonic winner stays J0740. Under the J0952 floor, one nucleonic J0437 failure remains, no hyperonic exclusive failure remains, and neither family gains a passer.
```

```text
change it
```

```text
start working
```

### Section I

```text
Improve Section I only by inserting three paragraphs before the existing text. Leave every cut, mass, radius, and the nsplitn_{\rm split}nsplit​ definition unchanged. Do not add pass counts, the J0740 split, or the crust-attachment result.

1. One paragraph on the tension: soft enough near 1.4 M⊙1.4\,M_\odot1.4M⊙​ for the Abbott et al. tidal window, stiff enough at higher density for the Fonseca mass and the Salmi radius. Cite only those papers.
2. One paragraph on composition: nucleonic, hyperonic, and hybrid matter answer that tension differently. Hyperons soften the pressure. The Kojo, Baym, and Hatsuda crossover can raise it again. Dexheimer and Schramm stay the citation for the chiral mean-field tables. Add no review you have not opened.
3. One paragraph on the gap: Rutherford et al. infer one continuous equation of state with no family label. Jacobi et al. reweight a nucleonic Skyrme prior, which cannot contain the hybrid tables. Neither makes a leave-one-out count on one CompOSE catalog with one solver. Save their intervals for Section IV.
Review this fix
```

```text
Put the tension and the composition before the three questions. Put only the gap paragraph after line 30. A reader needs the soft-versus-stiff conflict, and the three compositions, before being asked for a leave-one-out count. The gap paragraph is the one that has to follow the questions, because that is where “leave-one-out on one CompOSE catalog” belongs.

The Salmi window needs the same correction you made for Abbott. It is an interval. A star at that mass fails it when the radius is too small or too large. “Not too compact” covers only one side. The Fonseca floor is the one-sided piece: the star has to remain massive.

Delete the last two sentences. Keeping them preserves “does the most excluding work,” which treats the mass-floor zero as an observation. Every cut sentence above those two stays.
```

```text
Move the bibliography entries for Abbott, Fonseca, Salmi, Kojo, Rutherford, and Jacobi to the order of their first citation. The new paragraphs cite them before Haensel and Douchin. Leave each entry’s text as it is. Typel et al. should be cited at the first use of CompOSE in the gap paragraph. That entry is already in the bibliography.

In the tension paragraph, a Salmi failure is a radius outside the interval when the star reaches the mass named in that cut. The existing sentence already says a maximum mass below that mass fails. The new sentence should not replace that rule.
```

```text
review the fix
Replace the opening of Section I, through the gap paragraph, with the text below. Leave the catalog, the cuts, the swaps, and the definition of \(n_{\rm split}\) as they are. Delete the Dexheimer and Schramm sentence. Delete the repeated sentence that the mass, radius, and tidal deformability are fixed by the equation of state, so it is said only once.

The mass, radius, and tidal deformability of a cold, beta-equilibrated neutron star are fixed by its microphysical equation of state. Near \(1.4\,M_\odot\), the tidal window of Abbott et al. bounds \(\Lambda_{1.4}\) from both sides, and the radius window of Choudhury et al. bounds the circumferential radius from both sides at the low mass named in that cut. The floor of Fonseca et al. sets a lower edge on the maximum mass. Once a star reaches the mass named in the radius cut of Salmi et al., that window bounds the radius from both sides.

Nucleonic matter contains neither hyperons nor deconfined quarks. Hyperons add degrees of freedom that lower the pressure. The quark–hadron crossover of Kojo, Baym, and Hatsuda can stiffen the equation of state. These are separate mechanisms.

For a predeclared catalog of such equations of state, integrated with one solver, this paper asks three questions. Which models pass four baseline cuts? Which single cut rejects the most models that pass the other three, within each composition family? And does a predeclared split density, \(n_{\rm split}\), lie below the central density of a \(1.4\,M_\odot\) star or between that density and the central density of a \(2.07\,M_\odot\) star?

Rutherford et al. infer one continuous equation of state and assign no nucleonic, hyperonic, or hybrid label. Jacobi et al. reweight a nucleonic Skyrme prior, which cannot represent hybrid matter. Neither paper makes a leave-one-out count on one CompOSE catalog with one solver.

Do not add numbers, pass counts, or the crust result. Move the bibliography entries into the new order of first citation: Abbott, Choudhury, Fonseca, Salmi, Kojo, Rutherford, Jacobi, Typel, then Haensel and Douchin. Dexheimer and Schramm stay where Section II first cites them. Do not change the text of any entry.
```

```text
fix it
```

## D. Iteration and research decisions

The cuts, the counts, and \(n_{\mathrm{split}}\) stayed the outputs of the solver. The revisions below changed what the paper says those results mean, or which interval a swap names.

### Dittmann, introduction only

The issue was that “fully ionized hydrogen analysis” does not pick a window. Dittmann et al. (2024) print two \(H_{\mathrm{full}}\) 68% windows. The check was the paper against `protocol.md`. The unbounded joint NICER and XMM-Newton headline, \(12.92^{+2.09}_{-1.13}\,\mathrm{km}\) at \(2.08\,M_\odot\), so \(11.79\) to \(15.01\,\mathrm{km}\), was accepted. The tighter \(R_{\mathrm{eq}}<16\,\mathrm{km}\) window was not used. This revision is recorded for the introduction only, in `note/scientific_revisions.md`. Section II was not edited in that revision.

Two suggestions in the same pass were left unchanged. One was to print extra digits on the Romani \(2.18\,M_\odot\) floor. The other was to re-cite the crust. The existing sentences already matched the adopted cut and the attachment code. Those are N1 and N2 in `note/scientific_revisions.md`.

### The APR file, Section II only

The issue was that the validation APR row was being tied to CompOSE 327 and 328. Those two catalog tables are rejected as acausal. The check was `solver/check_step5.py` and `results/step5_sly_apr.txt`: the validation file is `data/compose/APR`, compared with the `eos.mr` sequence shipped with that file. Section II now says so, and says that 327 and 328 are not that row. This change is Section II only.

### The two groups of 22, the sign of the gap, and the mass floor

The issue was that the nucleonic overlap of 22 and the low-mass-only group of 22 were being treated as the same set, and that the mass-floor column of zero was being read as a measured exclusion. The check was `results/scores.csv`, `results/leave_one_out.txt`, and `results/step7_swaps.txt`. The low-mass-only group is 16 nucleonic and 6 hybrid. It is not the nucleonic overlap of 22. The low-mass-only median of \(\log_{10} P\) is the higher one, by the stored gap \(0.271423\). The mass-floor column is zero because passing the Salmi window already requires \(M_{\mathrm{TOV}}\ge 2.073\,M_\odot\), which is above the floor \(2.01\,M_\odot\).

These three points are in Sections III and IV. Section V also states the mixed families and the gap.
