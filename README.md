# Leave-one-out CompOSE EOS exclusions

Code, frozen scores, and figures for the PHYS1002 paper
*Leave-one-out exclusions of microphysical neutron-star equations of state by multi-messenger observations*.

The cuts, counts, and \(n_{\mathrm{split}}\) in the paper are taken from the files under `results/`. Do not replace those numbers by hand.

## Layout

| Path | Role |
| --- | --- |
| `solver/` | TOV / tidal solver, catalog scoring, swaps, figure scripts |
| `results/scores.csv` | Complete scoring table (109 kept tables) |
| `results/curves/` | Mass–radius sequences for the 55 scored models |
| `results/figures/` | PDFs used as Figs. 1–3 |
| `results/leave_one_out.txt` | Family leave-one-out counts |
| `results/step7_swaps.txt` | Sensitivity swaps and recorded \(n_{\mathrm{split}}\) |
| `results/nsplit_gap_sensitivity.txt` | Gap-threshold check for \(n_{\mathrm{split}}\) |
| `results/rejection_table.csv` | Non-monotonic / acausal / failed rows |
| `protocol.md` | Predeclared cuts and pressure-gap rule |
| `catalog/compose_inclusion.md` | Kept CompOSE ids and family labels |
| `note/` | Research note |

The manuscript under `paper/` is local-only and is listed in `.gitignore` (not published on the remote).

Raw CompOSE EOS tables (`data/catalog/`, `data/compose/`) and HTML cache are not shipped. They are required only for a full re-score.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run modules from the repository root so `import solver` resolves.

## Reproduce Tables III–V from frozen scores

Paper labels in Sec. III:

| Paper | Label | Source |
| --- | --- | --- |
| Table III | `tab:outcomes` | Status counts in `results/scores.csv` |
| Table IV | `tab:loo` | `results/leave_one_out.txt` (also rewritten by `step7`) |
| Table V | `tab:passers` | Passer rows in `scores.csv` (`n_c_1.4`, `n_c_2.07` for ids 237–239) |

Recompute leave-one-out, the three swaps, and baseline \(n_{\mathrm{split}}\) (gap \(0.1\)):

```bash
python -m solver.step7
```

Output: `results/step7_swaps.txt`, `results/step7_passes.csv`, and related step-7 files. The exclusive groups must remain 22 (low-mass-only) and 15 (high-mass-only).

## Reproduce Figures 1–3

| Paper | File | Script |
| --- | --- | --- |
| Fig. 1 | `results/figures/mass_radius.pdf` | `solver/make_figures.py` |
| Fig. 2 | `results/figures/tidal.pdf` | same |
| Fig. 3 | `results/figures/pressure_density.pdf` | same |

With `results/scores.csv` and `results/curves/*.txt` present:

```bash
python -m solver.make_figures
```

The script checks that 55 scored curves exist, that the exclusive groups are 22 and 15, and writes `results/figures/checks.txt`.

## Pressure-split gap sensitivity

Baseline definition (`protocol.md`, `solver/step7.py`): median \(\Delta\log_{10}P \ge 0.1\) **and** disjoint pressure ranges on the grid \(n/n_0 = 0.05, 0.10, \ldots\).

Repeating the search on the same groups with gaps \(0.05\), \(0.10\), and \(0.15\) returns the same split,

\[
n_{\mathrm{split}}/n_0 = 2.15.
\]

At \(n/n_0 = 2.10\) the median gap is already \(\approx 0.270\), but the ranges still overlap. Inside \(0.05\)–\(0.15\) the binding condition is the disjoint-range requirement. Recorded numbers: `results/nsplit_gap_sensitivity.txt`.

## Optional: full re-score from CompOSE

1. Place cold CompOSE tables for the ids in `catalog/compose_inclusion.md` under `data/catalog/` (and related paths used by `solver/score_catalog.py`).
2. Score:

```bash
python -m solver.score_catalog
```

3. Then `python -m solver.step7` and `python -m solver.make_figures`.

Validation of the solver against CompOSE SLy4 and APR `eos.mr` sequences:

```bash
python -m solver.check_step5
```

Compare output to `results/step5_sly_apr.txt`.
Resolution of $\Lambda_{1.4}$ on the same two tables (no published $\Lambda$ reference):

```bash
python -m solver.check_lambda_convergence
```

Output: `results/lambda_convergence.txt`.

## Data availability

Solver under `solver/`, complete scores in `results/scores.csv`, and the figure/table recipes above.
The manuscript itself is not included in this repository.
