# Paper section list

Physical Review D Research Article. Course content (literature, originality, methods, conclusions) lives inside these headings. Do not add sections titled Literature Review, Original Contribution, or Analysis and Evidence.

The remaining unwritten pieces are specified in `paper/plans/remaining_plan.md`. Style: `writing-style/README.md`. Scientific content: `AGENTS.md` and `protocol.md`.

| Order | Heading | Numbered? | What to write | Status |
| --- | --- | --- | --- | --- |
| — | Title, author, affiliation (name + student ID) | No | Exact title; byline | In `introduction.tex` |
| — | Abstract | No | One paragraph with the baseline counts | In `introduction.tex` |
| **I** | **Introduction** | Yes | Tension, composition, questions, gap, then the catalog and cuts | In `introduction.tex` |
| **II** | **Methods** | Yes | Catalog, crust, solver, SLy/APR check, four cuts, leave-one-out, \(n_{\rm split}\), three swaps | Drafted in `paper/sections/section_II.tex` |
| **II.A** | Catalog and families | Subsection | CompOSE rules, families, density floor, crust, causality | In `section_II.tex` |
| **II.B** | Stellar-structure solver | Subsection | \(M_{\rm TOV}\), \(R(M)\), \(\Lambda_{1.4}\), two central densities | In `section_II.tex` |
| **II.C** | Validation | Subsection | SLy and APR vs `eos.mr`; stated tolerance | In `section_II.tex` |
| **II.D** | Baseline cuts | Subsection | GW170817, J0437, J0740 (Salmi), Fonseca mass floor | In `section_II.tex` |
| **II.E** | Leave-one-out and \(n_{\rm split}\) | Subsection | Unique failures, overlap, low- vs high-mass-only, gap and grid | In `section_II.tex` |
| **II.F** | Sensitivity swaps | Subsection | Dittmann; common 90%; J0952 floor | In `section_II.tex` |
| **III** | **Results** | Yes | Computed counts and densities | Drafted in `paper/sections/section_III.tex` |
| **III.A** | Catalog outcomes | Subsection | Entrants, rejects, four-cut passers by family | In `section_III.tex` |
| **III.B** | Leave-one-out | Subsection | Per family, which single cut rejects most; J0437 and tidal overlap | In `section_III.tex` |
| **III.C** | Split density | Subsection | \(n_{\rm split}\) vs \(n_c(1.4)\) and \(n_c(2.07)\) of full passers | In `section_III.tex` |
| **III.D** | Sensitivity | Subsection | How those counts change under each swap | In `section_III.tex` |
| **IV** | **Discussion** | Yes | Comparison, split density, uncertainties | Drafted in `paper/sections/section_IV.tex` |
| **V** | **Conclusions** | Yes | The three answers and the two open items | Drafted in `paper/sections/section_V.tex` |
| — | Acknowledgments | No | Only if a person or facility is named | Omit |
| — | Data availability | No | Catalog, solver, and `results/scores.csv` | In `introduction.tex` |
| — | AI use | No | Short disclosure; not a coauthor. Prompts stay in the note | In `introduction.tex` |
| **A** | Appendix: model list | Appendix | One-column table of CompOSE id, name, family, and status/pass bits for the 109 kept tables | In `paper/sections/appendix_models.tex` |
| — | References | No | Numeric, titles on every entry, in first-citation order | In `introduction.tex` |

Appendix A (solver check) and Appendix C (cut windows) are not separate sections. The solver comparison is the validation table in Section II. The cut windows are in Sections I and II. Do not copy them again.

Figures and tables sit inside II–III and Appendix A. The solver check and the cut windows stay in Section II; they are not appendices. The research note is `note/research_note.md`.
