# Fix plan for Section I

Edit `paper/introduction.tex` between `\section{Introduction}` and `\input{section_II}`, and reorder `\bibitem` entries there. Do not edit the abstract or Sections II–V. Leave the text of every bibliography entry as it is.

Two insertions and one deletion. Every existing cut, mass, radius, swap, and \(n_{\rm split}\) sentence stays, including the crust recipe as written. Do not add pass counts, the missing-star versus \(11.61\,\mathrm{km}\) split, or the result that the crust splice attached no row.

## Order

1. Tension paragraph, then composition paragraph. These two come before the three questions.
2. The existing question paragraph stays next, unchanged, from “The mass, radius, and tidal deformability…” through the sentence that ends with the central density of a \(2.07\,M_\odot\) star.
3. Gap paragraph immediately after that question paragraph, before “The catalog contains only…”
4. Delete the last two sentences of Section I. Everything from “A model passes the baseline…” through “\(n_{\mathrm{split}}\) is left undefined” stays.

## Tension

One paragraph. Cite only Abbott et al. (2018), Fonseca et al. (2021), and Salmi et al. (2024).

The Abbott tidal window and the Salmi radius window are intervals. A star fails the Abbott window when \(\Lambda_{1.4}\) is too small or too large. For Salmi, the new sentence covers only the case in which the star reaches the mass named in that cut: the radius then fails when it lies outside the interval, too small or too large. The existing sentence already says that a maximum mass below that mass fails the cut. Do not replace that rule, and do not fold it into the new sentence. The Fonseca floor is the one-sided piece: the maximum mass has to reach the lower edge already stated below.

Do not write “soft enough,” “stiff enough,” or “not too compact.” Do not reprint \(70\)–\(580\), \(2.01\,M_\odot\), or \(11.61\)–\(13.77\,\mathrm{km}\). Do not say these three papers are the whole baseline. J0437\(-\)4715 stays in the existing cut list.

## Composition

One paragraph, after the tension and before the questions. No review that is not already in the bibliography.

Nucleonic, hyperonic, and hybrid matter are three compositions, and they bear on the tension in different ways. Hyperons add degrees of freedom that lower the pressure. State that without a new citation, and do not attach it to Dexheimer and Schramm. The quark–hadron crossover of Kojo, Baym, and Hatsuda can stiffen the equation of state. Cite Kojo, Baym, and Hatsuda, ApJ **934**, 46 (2022). Do not write that this crossover undoes hyperon softening.

Dexheimer and Schramm remain the citation for the chiral mean-field tables only, the same use as in Section II. Do not claim that nucleonic matter as a class is the stiff answer.

## Gap

One paragraph, only after the three questions.

Rutherford et al. infer one continuous equation of state and assign no nucleonic, hyperonic, or hybrid label. Jacobi et al. reweight a nucleonic Skyrme prior. That prior cannot represent hybrid matter. Neither paper makes a leave-one-out count on one CompOSE catalog with one solver. Cite Typel et al. at the first use of the word CompOSE in this paragraph. The entry is already in the bibliography. Do not add a second Typel entry.

Do not say the prior cannot contain the passers. Do not quote either paper’s intervals. Those intervals stay in Section IV.

## Delete

Remove only these two sentences:

- “The leave-one-out count identifies which observation does the most excluding work inside each composition family.”
- “The split density asks whether that distinction lies below the central density of a \(1.4\,M_\odot\) star or between that density and the central density of a \(2.07\,M_\odot\) star.”

The question paragraph already asks which single cut rejects the most models that pass the other three, and where \(n_{\rm split}\) sits. The deleted pair would treat the mass-floor zero as an observation.

## Bibliography order

After the new paragraphs, the first citations run Abbott, Fonseca, Salmi, Kojo, Dexheimer and Schramm, Rutherford, Jacobi, then Typel at CompOSE, then Haensel and Douchin in the crust paragraph. Move the existing entries into that order. Leave each entry’s text unchanged. Dexheimer and Schramm move with the named six because the composition paragraph cites them before Haensel.

The block at the start of `thebibliography` becomes:

1. `Abbott:2018`
2. `Fonseca:2021`
3. `Salmi:2024`
4. `Kojo:2022`
5. `Dexheimer:2008`
6. `Dexheimer:2010`
7. `Rutherford:2024`
8. `Jacobi:2026`
9. `Typel:2015`
10. `Haensel:2004`
11. `Douchin:2001`

Then Choudhury, Dittmann, Romani, and the remaining entries in their present order.
