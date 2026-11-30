# Plan for the remaining parts

The main text is drafted. Write only the pieces below. Do not edit Sections I–V, the abstract, or the existing bibliography entries. Do not add a count, a cut, or a density that is not already in `results/scores.csv` or `results/step7_swaps.txt`.

## Paper: Appendix A, the model list

REVTeX letters the first appendix A. This is that appendix. Do not call it Appendix B. There is no solver appendix and no window appendix.

One appendix, `\appendix` then `\section{Model list}`, input after Section V and before the data-availability note. Add `\usepackage{longtable}` to the preamble of `paper/introduction.tex`. That line is outside Sections I–V. One `longtable` of the 109 kept tables, in the row order of `results/scores.csv`.

Columns:

- CompOSE id
- name, from `results/scores.csv`. It matches `catalog/compose_html_fields.csv` on all 109 rows
- family, from the score file
- status, the stored word: `scored`, `rejected_table`, or `failed`. Do not print `rejected` unless the caption says that `rejected_table` is shown as rejected
- for a scored row, the four pass bits and `pass_baseline`
- for a `rejected_table` row, non-monotonic and acausal, and no invented pass bits
- for the failed row, CompOSE 369, the stored error copied as `RuntimeError: the sequence has fewer than four converged stars`
- the reference text, the whole `references` field from `compose_html_fields.csv`. Ninety-six of those fields list more than one paper. Paste the field. Do not pick an original paper out of it

Do not add these 109 papers to `thebibliography`. Do not include the validation files `data/compose/APR` or `data/compose/SLY4`. Do not restate the passer counts in prose beyond one sentence that the bits match Section III.

## Paper: AI-use disclosure

One unnumbered section after the data-availability note and before the bibliography. Three or four sentences.

An AI assistant was used to draft and revise text and to check the manuscript against the score file. The assistant is not a coauthor. The cuts, the counts, and \(n_{\rm split}\) are the outputs of the solver and the files named in the data note. The prompts and the decisions about what to accept are in the research note.

Do not name a model, a date, or a prompt in this paragraph. Do not thank the assistant.

## Paper: do not add

- Acknowledgments, unless a person or a facility is named later.
- A solver appendix or a window appendix. Both are already in Section II. Skipping them is why the model list is Appendix A.
- A second data-availability paragraph.

## Research note

New file `note/research_note.md`, with the same title, name, and student ID as the paper. Headings A–D only. This note explains decisions. It does not recompute the catalog.

### A. Scientific problem and contribution

State the three questions as they stand in Section I. The scope is cold, beta-equilibrated CompOSE tables, one solver, four baseline cuts. The contribution is the family leave-one-out and \(n_{\rm split}\), set against Rutherford et al. and Jacobi et al. as Section IV does. Say how the question was fixed before scoring. Do not add a new comparison.

### B. Target journal and length

Target: Physical Review D, Research Article. Link the current PRD author guidelines. The representative articles are the three PDFs in `writing-style/`: Li, Sedrakian, and Alford, arXiv:1911.00276; Ferreira et al., arXiv:2105.06239; Miao et al., arXiv:2402.02799. They were used for tone and structure, not for their posteriors or their windows.

Length: report the page count of the compiled `paper/introduction.pdf` after Appendix A is included, and say that the count is the REVTeX preprint, including figures, tables, and references. Do not invent a word count or a PRD page cap. The earlier working length, on the order of those three articles, is the proposed length; the compiled preprint is the final length.

### C. AI tools and prompts

Name these four tools, and only these, with the use stated for each:

- Gemini, for checking some data and the use of references.
- Cursor, for coding, for running the results, and for generating paragraphs.
- Grok, for brainstorming research topics and for criticizing the paragraphs.
- SciX, for the literature records of Abbott et al. (2018), Fonseca et al. (2021), Choudhury et al. (2024), Salmi et al. (2024), Dittmann et al. (2024), and the papers named in the model-list reference fields.

Leave the unused entries in `ai-tools.md` out. Do not list DeepSeek or Wolfram|Alpha. Do not add a tool, a prompt, or a task that was not actually used.

Copy only prompts that were actually typed, in that wording. A prompt that was not typed does not go in the note. `note/scientific_revisions.md` records the Dittmann wording change. It is not a substitute for the prompt list.

### D. Iteration and research decisions

At least two revisions, each with the issue, what was checked, what was kept or dropped, and what changed in the paper.

1. The Dittmann swap, as recorded in `note/scientific_revisions.md`, names the unbounded headline \(12.92^{+2.09}_{-1.13}\,\mathrm{km}\) at \(2.08\,M_\odot\). That revision is recorded for the introduction only. Do not write that Section II was edited in it.
2. The APR validation file is Section II only. `data/compose/APR` is not CompOSE 327 or 328.
3. The two groups of 22, the sign of the stored gap \(0.271423\), and the mass-floor arithmetic are Sections III and IV. Section V also states the mixed families and the gap. Do not write that Section V was left unchanged.

Do not add a revision that was only considered and declined, except as a sentence that it was left unchanged. N1 and N2 in `note/scientific_revisions.md` are that kind of sentence.
