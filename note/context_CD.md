# Context for note sections C and D

Evidence for the research note. This file is not the note. Prompts below are copied from this Cursor session or from `note/research_note.md`. Gemini and Grok chat wording is not here, because it was not saved in this session. No prompt is filled in from memory.

Tools named by the author for the paper: Cursor (solver, scores, drafting), Gemini (checks of draft sentences against the papers), Grok (topic choice and criticism of plans), SciX (literature search; query given as “nucleonic hyperonic hybrid neutron star equation of state”). This Cursor session ran as Grok. Gemini, Grok-web, and SciX version numbers were not recorded here.

Human decisions in this session: which option to accept, which numbers may be cited, and what stays out of the baseline counts. The solver and `results/scores.csv` supply the counts. Draft sentences were checked against that file before they were kept.

---

## C. AI tools and prompts

### C1. Pressure-split threshold

Prompt:

```text
Issue 2. Your pressure-split result still needs threshold robustness testing
...
For example:
Δlog10 P = 0.05, 0.10, 0.15.
If the resulting split density changes substantially, your physical interpretation needs to be more cautious.
```

Response that was kept: the same exclusive groups of 22 and 15 were rerun in `solver/step7.py`. All three gaps return \(n_{\mathrm{split}}/n_0=2.15\). At \(n/n_0=2.10\) the median gap is \(0.269773\) and the ranges still overlap. Record: `results/nsplit_gap_sensitivity.txt`. The baseline gap stays \(0.1\).

### C2. Literature gap

Prompt:

```text
1. A more comprehensive critical literature review
...
You need to demonstrate why your particular method provides information that existing EOS comparison studies cannot provide.
```

Then, after three options were set out:

```text
choose A
```

Response that was kept: two paragraphs were added to Section I before Rutherford and Jacobi, citing Oertel et al. (2017), Weissenborn et al. (2012), Alford et al. (2008), Annala et al. (2018), and Li, Sedrakian, and Alford (2020). The claim added is that those papers do not report a family leave-one-out on one CompOSE catalog. Pass counts were not changed.

### C3. Reproducibility, without putting the paper on GitHub

Prompts:

```text
how to do this
- Priority 2 — Reproducibility
...
- Explain the sensitivity of the pressure-split density to the selected threshold.
```

```text
finish the documentation (readme), edit .gitignore, then push it
```

```text
please take down my paper and add it to gitignore i dont want others to see it
```

```text
our paper and note is the only two submission, so u should not point to readme in the paper, the most u can do is to point out the github link and very briefly mention README
```

```text
fix it
```

Response that was kept: `README.md` lists `python -m solver.step7` and `python -m solver.make_figures`. `results/scores.csv`, `results/curves/`, and `results/nsplit_gap_sensitivity.txt` are in the repository. `paper/` is gitignored. The manuscript Data availability sentence is only the URL `https://github.com/lostbitxxx/phys1002` plus one clause that a short README lists how to regenerate the figures and tables.

### C4. Tidal validation: stop rather than guess

Prompt:

```text
fix it, if u have to guess, stop and tell me
```

The request was an independent published \(\Lambda_{1.4}\) for the CompOSE SLy4 and APR files. Published SLy values that were opened do not match one table: Kim et al., Phys. Rev. C 98, 065805 (2018), print \(\Lambda(1.4\,M_\odot)=312.9\) at \(R=11.82\,\mathrm{km}\); Krastev and Li give \(k_2\) and \(R\) that convert to about \(297.5\) at \(R=11.72\,\mathrm{km}\). The solver on the CompOSE SLy4 file gives \(\Lambda_{1.4}=298.041\) at \(R_{1.4}=11.686\,\mathrm{km}\) (`results/step5_sly_apr.txt`). CompOSE `eos.mr` has no \(\Lambda_{1.4}\).

Human choice:

```text
choose A
```

Option A was: do not pick one of those papers as the tolerance. What was added instead is a resolution check on the same two files (`solver/check_lambda_convergence.py`, `results/lambda_convergence.txt`): default versus tighter ODE shifts \(\Lambda_{1.4}\) by less than \(10^{-3}\); changing the central-pressure sample count from 48 to 96 shifts it by at most \(0.060\).

### C5. J0740 mass support versus radius

Prompt:

```text
You do not need to redo your entire calculation. You need to separate the two exclusion mechanisms in the presentation.
...
3. Add the two counts to Table IV, either as separate columns or separate subcolumns.
4. Revise the abstract and discussion so they do not describe every J0740 exclusion as a radius exclusion.
```

Response that was kept, counted from `results/scores.csv` for models that fail only the J0740 window: nucleonic 2 with no star at \(2.073\,M_\odot\) and 2 with radius below \(11.61\,\mathrm{km}\); hyperonic 1 and 0; hybrid 1 and 3. Table IV keeps the combined “Only J0740” column and adds “No star” and “Radius”. The abstract no longer calls every one of those failures a radius exclusion.

### C6. Affiliation

Prompt:

```text
Author affiliation. Missing. You show your name with superscript 1, but the corresponding institution or department is not provided.
i am an ug student from cse department in hkust
```

Response that was kept: affiliation is the Department of Computer Science and Engineering, The Hong Kong University of Science and Technology, Clear Water Bay, Hong Kong. Student ID 21179270 stays on the paper.

### Earlier prompts already copied

The Section I–V drafting prompts, the “keep locked counts” feedback, and the model-name corrections are already in `note/research_note.md` under “C. AI tools and prompts”. They are not repeated here.

---

## D. Iteration and research decisions

### D1. Initial approach

The question, the four cuts, and \(n_{\mathrm{split}}\) were fixed before scoring (`protocol.md`, `AGENTS.md`). Later edits were not allowed to replace those counts. Comparison papers stayed Rutherford et al. and Jacobi et al. until the literature option below.

### D2. EOS screening

Catalog rule, already in the paper: 109 kept CompOSE tables (74 nucleonic, 11 hyperonic, 24 hybrid); 55 scored; 53 rejected as non-monotonic or acausal; CompOSE 369 does not converge. The APR validation row is `data/compose/APR`, not CompOSE 327 or 328. Those two catalog tables are rejected as acausal. That split is recorded in `note/research_note.md` and `results/step5_sly_apr.txt`.

### D3. Numerical validation and convergence

Decision: do not cite a published \(\Lambda_{1.4}\) that belongs to a different SLy or APR radius. Evidence is the stop in C4 and `results/lambda_convergence.txt`. Mass and radius tolerances stay the largest `eos.mr` differences in `results/step5_sly_apr.txt`: \(3.86\times 10^{-3}\,M_\odot\), \(0.029\,\mathrm{km}\), \(0.033\,\mathrm{km}\). The constant-density Love check against Chan et al. stays \(1.15\times 10^{-5}\).

### D4. Observational constraints and the J0740 classification

Decision: keep one combined Salmi window, and show that exclusive failures of that window are not all radius failures. Evidence is C5 and Table IV. Passing that window already requires a star at \(2.073\,M_\odot\), which sits above the Fonseca floor \(2.01\,M_\odot\), so an exclusive mass-floor failure cannot occur on the baseline. That arithmetic was already in Section IV before the two columns were added.

### D5. Rotation mismatch

Prompt:

```text
Keep the baseline results unchanged and add a quantified rotation-related limitation.
```

A Hartle–Thorne replacement of the baseline was declined in the same discussion. The reason given was that PSR J0740+6620 spins at 2.8857 ms, and Salmi et al. quote a coordinate equatorial radius, so a slow-rotation circumferential radius would not be the same quantity as the cut. The baseline pass bits were not recomputed.

The quantified gaps, from `results/scores.csv`, for models that fail only one radius window:

- J0740, static radius below \(11.61\,\mathrm{km}\): KBH(QHC21_AT) and BFH(QHC19-D) by \(0.13\,\mathrm{km}\), ABHT(QMC-RMF3) by \(0.20\,\mathrm{km}\), BFH(QHC19-C) by \(0.26\,\mathrm{km}\), XMLSLZ(TW99) by \(0.83\,\mathrm{km}\).
- J0437, static radius above \(12.31\,\mathrm{km}\): QHC21 A–D by \(0.04\)–\(0.06\,\mathrm{km}\).
- The four exclusive “no star” cases miss \(2.073\,M_\odot\) by \(0.006\)–\(0.036\,M_\odot\). A radius correction does not create that star.

Section II already says no rotation correction is applied. The paragraph that lists these kilometer gaps was requested and was not the edit that fixed “Table ??”. After two `pdflatex` passes, that sentence reads “Table VI lists the 109 kept tables. The summary counts are in Sec. III.”

### D6. Pressure-split diagnostic

Decision: do not retune the predeclared gap \(0.1\). The check in C1 shows that \(0.05\), \(0.10\), and \(0.15\) select the same grid point because the ranges become disjoint at \(n/n_0=2.15\), not because the gap cut is fine-tuned. Stored gap at that point: \(0.271423\). The low-mass-only median is the higher one. The low-mass-only group of 22 is 16 nucleonic and 6 hybrid. It is not the nucleonic overlap of 22 in Table IV.

### D7. Referee-style revisions that changed the wording

| Issue | Human choice | What changed | What did not change |
| --- | --- | --- | --- |
| Pressure-gap robustness | Run \(0.05\), \(0.10\), \(0.15\) | Sections II–IV and `results/nsplit_gap_sensitivity.txt` | Baseline \(n_{\mathrm{split}}\) |
| Narrow literature review | Option A | Five citations in Section I | Rutherford and Jacobi remain the closest gap |
| Realistic-EOS \(\Lambda_{1.4}\) | Option A: do not guess a published value | Resolution shifts on SLy4 and APR | No \(\Lambda\) tolerance taken from Kim or Krastev and Li |
| J0740 called a radius exclusion | Split the presentation | Table IV columns “No star” and “Radius”; abstract and Sections III–V | Combined window and the pass bits |
| Rotation | Keep the baseline; do not adopt Hartle–Thorne as the cut | Gaps listed in D5 | Pass/fail table |
| Data availability | GitHub link, not a README tutorial inside the paper | Two sentences and the URL | `paper/` stays local |
| Missing affiliation | HKUST CSE, keep the student ID | Author block | Title and counts |

Two earlier revisions, already written up in `note/scientific_revisions.md`, stay part of this list: the Dittmann swap was tied to the unbounded headline \(11.79\)–\(15.01\,\mathrm{km}\) at \(2.08\,M_\odot\), and the Romani extra-digit suggestion and a crust re-citation were declined.

---

## Added from the grading-review chat

The drafting prompts, the locked-count feedback, and the Section I replacement paragraph are already in `note/research_note.md`. They are not copied again. What follows is only the review evidence that this file did not already record.

### C8. Rubric review before the later referee list

Prompt:

```text
up til now the agent has generated up to section IV of the paper. As a professor in physics, I want you to identify the weaknesses in the paper according to the grading rubrics in the assignment. And check up to section IV that the paper is journal standard. And ai slang problem
```

Human follow-up after the literature mark was argued as 3 of 5:

```text
Please write the fix if i want to raise lit mark from 3 to 5
```

Response that was kept: Section I was rewritten in place. The opening now says the equation of state fixes the mass, radius, and tidal deformability; Abbott and Choudhury bound the star from both sides near \(1.4\,M_\odot\); Fonseca sets a lower edge on the maximum mass; Salmi bounds the radius from both sides once the star reaches the mass in that cut. Hyperons lowering the pressure and the Kojo, Baym, and Hatsuda crossover are left as separate mechanisms. No new review paper was added in that edit. The full replacement paragraph is the Section I block already in `note/research_note.md`.

A wider literature review was declined in the same chat. The reason given was the catalog, not a missing citation: five scored hyperonic tables, four of them failing more than one cut, and 53 tables removed as non-monotonic or acausal before any cut. That decline is earlier than, and separate from, the five citations added later under C2.

### D8. Crust splice did not change this run

`results/scores.csv` has `crust_attached` false on all 109 kept rows. Section II states that the SLy splice therefore did not alter the catalog that was scored. The splice rule in Section I was left as the rule. This is not the declined crust re-citation in `note/scientific_revisions.md`.

### D9. Where the mass-floor reason sits

The zero in the exclusive mass-floor column is recorded in Section III. The reason is only in Section IV: passing the Salmi window already requires \(M_{\mathrm{TOV}}\ge 2.073\,M_\odot\), above the Fonseca floor \(2.01\,M_\odot\). Section V states the mixed families and the gap. It does not give that reason. The sentence in `note/research_note.md` that places the mass-floor arithmetic in Section III as well as Section IV is the sentence this review rejected.
