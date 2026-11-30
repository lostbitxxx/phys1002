# AGENTS.md

## Decisions

When something important comes up, stop. Give the real options and wait for a decision. Do not pick one and continue.

Important means a choice that changes the catalog, a cut, a cited number, a source file, or what the paper is allowed to claim. Examples: two sources disagree on a density or a citation; a model could be kept or dropped; a family label could change; a source file would be deleted or replaced; a result is not yet computed.

For each choice, state what is at stake, then list the options with the consequence of each. Name a recommended option when the evidence supports one. Routine steps that follow a decision already given do not need a new question.

## Question and title

Title: Leave-one-out exclusions of microphysical neutron-star equations of state by multi-messenger observations. Question: In a predeclared catalog of cold, beta-equilibrated microphysical equations of state, integrated with one solver, which models pass the four baseline cuts; which single cut rejects the most models that pass the other three, within each composition family; and does \(n*{\rm split}\) lie below the central density of a \(1.4\,M*\odot\) star or between that density and the central density of a \(2.07\,M\_\odot\) star?

## Catalog and pass/fail rules

1. CompOSE only. Cold, beta-equilibrated, one table per published model. Families: nucleonic, hyperonic, hybrid. Keep tables that extend past a density limit fixed before scoring. Cite each model's original paper.
2. Reject non-monotonic or acausal tables. Attach a crust the same way whenever the table has none.
3. One solver supplies \(M*{\rm TOV}\), \(R(M)\), \(\Lambda(1.4)\), and central density at \(1.4\) and \(2.07\,M*\odot\).
4. Check the solver on SLy and APR against a published table. The difference is the stated tolerance.
5. A model passes GW170817 if \(\Lambda*{1.4}\) is inside 70–580, the Abbott et al. (2018) 90% interval \(\Lambda*{1.4}=190^{+390}_{-120}\) from the linear expansion about \(1.4\,M_\odot\). Do not also apply that paper's parameterized radius.
6. A model passes NICER if \(R(M)\) meets the published mass–radius region: Choudhury et al. (2024) for J0437−4715; Salmi et al. (2024) for J0740+6620. Use each paper's published headline credible level.
7. A model passes the mass cut if \(M\_{\rm TOV}\) is at least the \(1\sigma\) lower edge of Fonseca et al. (2021) for J0740+6620. Confirm that edge in the paper before scoring.
8. Leave-one-out: in each family, count models that fail only one cut. Also count the overlap of J0437 and GW170817 failures.
9. Low-mass-only failures fail J0437 or \(\Lambda*{1.4}\) and pass the mass floor and J0740. High-mass-only failures are the reverse. \(n*{\rm split}\) is the lowest \(n/n*0\) where the median \(\log*{10} P\) of these two groups differs by a gap fixed before the run and the pressure ranges no longer overlap. Compare \(n\_{\rm split}\) with the central densities of the models that pass every cut.

## Sensitivity swaps

Repeat the counts three times, one change each: Dittmann et al. (2024) instead of Salmi; every cut redrawn at a common 90%; J0952−0607 added as a second mass floor.

## Original versus already published

Original: family-stratified leave-one-out counts and \(n\_{\rm split}\) on published CompOSE tables, including hyperonic and hybrid models. Already done: parameterized posteriors, including Rutherford et al. (2024, ApJL) and Jacobi et al. (arXiv:2608.04092v2), a nucleonic Skyrme reweighting whose knockout shifts medians and excludes hyperons and first-order quark transitions. Use those posteriors only as comparison columns.

## Hard constraints

- Every reference must exist, match the bibliographic record, and support the claim.
- No invented masses, radii, tidal deformabilities, or survivor counts. Unpublished results wait for the solver.
- Code, catalog scores, and source tables must be linkable from the paper.
- Conclusions may state only the computed counts, the swap changes, and where \(n\_{\rm split}\) sits relative to the two central densities.

## Assignment

Submit a paper and a note, both with name, student ID, and title. Marks: question 2, literature 5, originality 5, reasoning and validation 7, human–AI collaboration 3, journal presentation 2, conclusions 1. A pure literature summary earns at most 1 of 5 originality marks. The note uses headings A–D, real prompts, and at least two scientific revisions.

## Paper

There is no fixed course-wide word target. Set the proposed length, structure, and level of detail from the current Physical Review D author guidelines and representative Research Articles, and justify that choice in the note. Write in English. Follow the journal's conventions for the abstract, sections, figures, tables, references, and disclosures. The paper must address:

- Introduction and literature review: an accurate, comprehensive, and critical account within the stated scope, covering foundational work, recent progress, competing explanations, and relevant evidence. Identify the unresolved issue and explain how the investigation builds on the closest previous studies.
- Original contribution: what the work adds and how it differs from existing research. This may be a new result, derivation, interpretation, constraint, historical finding, or a synthesis that resolves a specific inconsistency.
- Analysis and evidence: methods and assumptions, claims supported by traceable evidence, alternative explanations and uncertainties, and a check of the central results. Include or link the supporting calculations, source records, data, or code.
- Conclusion: answer the question at the level supported by the findings. Explain their significance and identify specific remaining questions.

## Journal

Target journal: Physical Review D, Research Article. Chosen because the contribution is a solver-validated, family-stratified diagnostic on published microphysical tables rather than a new observational measurement or a joint posterior.

Do not rewrite Section I. `paper/introduction.tex` is locked. The section list for the rest of the paper is `paper/sections.md`.

When writing Sections II–V, match the tone, sentence structure, and level of technical detail of the three PRD papers in `writing-style/` (see `writing-style/README.md`): Li, Sedrakian, and Alford (arXiv:1911.00276); Ferreira et al. (arXiv:2105.06239); Miao et al. (arXiv:2402.02799). Keep the locked content (cuts, counts, \(n_{\rm split}\), catalog rules) exactly as computed. Only the writing style follows those examples.
