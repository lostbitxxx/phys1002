# PRD writing-style references

**Do not rewrite Section I (Introduction).** The author locked `paper/introduction.tex` as it stands.

When writing **Sections II–V**, match the tone, sentence structure, and level of technical detail of these three PRD papers (PDFs in this folder):

- Li, Sedrakian, and Alford, arXiv:1911.00276 (`1911.00276v3.pdf`)
- Ferreira et al., arXiv:2105.06239 (`2105.06239v2.pdf`)
- Miao et al., arXiv:2402.02799 (`2402.02799v2.pdf`)

Keep the locked content exactly as computed: cuts, counts, \(n_{\rm split}\), and catalog rules (`AGENTS.md`, `protocol.md`, and the solver outputs). Only the writing style follows those examples. Open the PDFs; do not rely on generic “Physical Review style” from training data.

Target: Physical Review D, Research Article. These three files are the representative articles for structure, length, and tone. They are **style benchmarks only**. They do not redefine the catalog, cuts, solver, or what this paper may claim (`AGENTS.md` and `protocol.md` remain the scientific source of truth).

## Files

| File | Paper | Use as a model for |
| --- | --- | --- |
| `2402.02799v2.pdf` | Miao et al., Phys. Rev. D **109**, 123005 (2024) | Recent PRD length (~12 pages), abstract that states results, NICER + GW170817 wording, figures/tables |
| `1911.00276v3.pdf` | Li, Sedrakian, Alford, Phys. Rev. D **101**, 063022 (2020) | Nucleonic / hyperonic / hybrid families; \(M\), \(R\), \(\Lambda\) vs observations; model tables |
| `2105.06239v2.pdf` | Ferreira, Pereira, Providência, Phys. Rev. D **103**, 123020 (2021) | Methods then compatibility; TOV/\(\Lambda\); 90% GW interval; \(M\)–\(R\) and tidal figures |

## Copy

- One-paragraph, self-contained abstract (no citations, no “Sec. I”) that already reports the principal numbers.
- Roman-numeral sections; literature inside **I. Introduction**, not a heading called Literature Review.
- Methods (catalog, solver, cuts) **before** pass/fail counts.
- American English, numbered equations, numeric in-text citations `[n]`, titles on every bibliography entry (PRD preference).
- Figure and table captions that name the quantity, units, and the observational cut shown.
- Short conclusions that restate only what was computed.
- Working length: a complete Research Article on the order of these papers (~11–12 typeset pages), not a Letter.

## Do not copy

- Their Bayesian posteriors, piecewise or \(c_s\) parametrizations, or \(\tilde{\Lambda}\) intervals.
- Any GW170817 window other than Abbott et al. (2018) \(\Lambda_{1.4}=190^{+390}_{-120}\) (70–580).
- Physics outside this catalog (e.g. HESS J1731−347 in Miao et al.).
- Section titles from the course rubric (Literature Review, Original Contribution, Analysis and Evidence).

Rutherford et al. (2024, ApJL) and Jacobi et al. are comparison *science*, not this article-type benchmark.

## Before finishing a paper draft

Check the new text against at least one of the PDFs for: abstract shape, section order, caption density, and how observational cuts are named. If the draft reads like a review essay or a lab report, rewrite it toward these articles.
