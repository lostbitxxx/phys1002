# Stage-1 execution plan

1. Confirm CompOSE download list and label families. Output: a frozen list of cold, beta-equilibrated tables with nucleonic, hyperonic, or hybrid labels, one model per row, and the density cutoff. Verify by checking that every row names a real CompOSE entry and a composition family before any file is scored.

2. Suggest suitable free AI tools for mathematical reasoning, programming, data analysis, literature research, and historical research. Output: a short list pairing each tool with the part of the work it would support. Verify by checking that each of those five uses has a free tool named and that the list is approved before any tool is used on the catalog.

3. Confirm the Fonseca et al. (2021) \(1\sigma\) mass edge, the Choudhury and Salmi headline credible regions, and the \(\log_{10} P\) gap. Output: a one-page protocol with those four numbers and the three swaps. Verify by matching each number to the cited paper or to the predeclared gap, with no survivor counts on the page.

4. Implement the stellar-structure and tidal solver with one crust treatment. Output: a script that reads a \(P(n)\) or \(P(\varepsilon)\) table and writes \(M_{\rm TOV}\), \(R(M)\), \(\Lambda(1.4)\), and the two central densities. Verify by reading the script and confirming it accepts a table and returns those four quantities.

5. Run the solver on SLy and APR and compare with one published reference table. Output: a three-column check of maximum mass, radius, and tidal deformability, plus the tolerance those differences set. Verify by confirming both reference values exist in the cited table and that the tolerance is the observed difference.

6. Score every catalog model on the baseline cuts and build the family-stratified leave-one-out counts, including the J0437–GW170817 overlap. Output: one row per model and a count table. Verify by recomputing one model's pass/fail from its stored \(\Lambda_{1.4}\), \(R(M)\), and \(M_{\rm TOV}\), and by adding the family counts by hand.

7. Repeat the counts for the Dittmann swap, the common 90% level, and the J0952 mass floor, then compute \(n_{\rm split}\) for the exclusive groups. Output: three extra count columns and the split density next to the two central densities of the models that pass every cut. Verify by checking that each column changes only one rule and that \(n_{\rm split}\) follows the predeclared \(\log_{10} P\) gap.

8. Generate the four required figures and the rejection table. Output: mass–radius, tidal deformability, pressure–density with \(n_{\rm split}\) marked, and the rejection table. Verify by confirming every curve and count traces to the score file and that no figure quotes a number absent from that file.
