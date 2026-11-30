"""Step 8 figures and the rejection table.

Curves and counts are copied from the score file, the saved sequences, and
the recorded n_split. The mass-radius panel draws the baseline windows only.
"""

import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from solver.constants import MEV_FM3_ERG_CM3, N0_FM3
from solver.score_catalog import (
    CURVES,
    LAMBDA_HI,
    LAMBDA_LO,
    MASS_J0437,
    MASS_J0740,
    MASS_MIN,
    R_J0437,
    R_J0740,
    SCORES,
)
from solver.step7 import exclusive_groups, _log_pressure

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "results" / "figures"
SWAPS = ROOT / "results" / "step7_swaps.txt"
REJECTION = ROOT / "results" / "rejection_table.csv"
CHECKS = FIGURES / "checks.txt"

FAMILY_COLOR = {
    "nucleonic": "#0072B2",
    "hyperonic": "#E69F00",
    "hybrid": "#009E73",
}
FAMILY_ORDER = ("nucleonic", "hyperonic", "hybrid")
GROUP_COLOR = {"low": "#0072B2", "high": "#D55E00"}


def _rows():
    return list(csv.DictReader(SCORES.open(encoding="utf-8")))


def _load_curve(model_id):
    path = CURVES / f"{model_id}.txt"
    data = np.loadtxt(path)
    if data.ndim != 2 or data.shape[1] != 3:
        raise RuntimeError(f"{path} is not a three-column sequence")
    return data


def _recorded_split():
    text = SWAPS.read_text(encoding="utf-8")
    match = re.search(
        r"n_split n/n0 ([0-9.]+) n ([0-9.eE+-]+) fm\^-3",
        text,
    )
    if match is None:
        raise RuntimeError("step7_swaps.txt has no n_split line")
    ratio = float(match.group(1))
    density = float(match.group(2))
    if abs(density / N0_FM3 - ratio) > 1e-6:
        raise RuntimeError("recorded n_split density and n/n0 disagree")
    return ratio, density


def _style():
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.size": 10,
            "axes.labelsize": 11,
            "legend.fontsize": 8,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def _save(figure, stem):
    figure.savefig(FIGURES / f"{stem}.pdf", bbox_inches="tight")
    figure.savefig(FIGURES / f"{stem}.png", dpi=160, bbox_inches="tight")
    plt.close(figure)


def mass_radius(scored):
    loaded = []
    for row in scored:
        curve = _load_curve(row["id"])
        mass = curve[:, 0]
        if abs(float(np.max(mass)) - float(row["M_TOV"])) > 1e-5:
            raise RuntimeError(f"id {row['id']} curve maximum does not match M_TOV")
        loaded.append((row, curve))
    passers = [row for row in scored if row["pass_baseline"] == "true"]
    if sorted(row["id"] for row in passers) != ["237", "238", "239"]:
        raise RuntimeError("baseline passers are not the three recorded hybrid models")

    figure, axis = plt.subplots(figsize=(7.0, 4.8))
    seen = set()
    radius_span = []
    mass_span = []
    for row, curve in loaded:
        if row["pass_baseline"] == "true":
            continue
        mass = curve[:, 0]
        radius = curve[:, 1]
        keep = mass >= 1.0
        radius_span.append(radius[keep])
        mass_span.append(mass[keep])
        label = row["family"] if row["family"] not in seen else None
        seen.add(row["family"])
        axis.plot(
            radius,
            mass,
            color=FAMILY_COLOR[row["family"]],
            lw=0.7,
            alpha=0.45,
            label=label,
            zorder=2,
        )
    for row, curve in loaded:
        if row["pass_baseline"] != "true":
            continue
        mass = curve[:, 0]
        radius = curve[:, 1]
        keep = mass >= 1.0
        radius_span.append(radius[keep])
        mass_span.append(mass[keep])
        axis.plot(radius, mass, color="black", lw=1.8, zorder=4)
    axis.plot([], [], color="black", lw=1.8, label="passes all four cuts")
    axis.plot(
        [R_J0437[0], R_J0437[1]],
        [MASS_J0437, MASS_J0437],
        color="#CC79A7",
        lw=2.4,
        solid_capstyle="butt",
        label=f"J0437 at {MASS_J0437:g}",
        zorder=5,
    )
    axis.plot(
        [R_J0740[0], R_J0740[1]],
        [MASS_J0740, MASS_J0740],
        color="#882255",
        lw=2.4,
        linestyle=(0, (1, 1.2)),
        solid_capstyle="butt",
        label=f"J0740 at {MASS_J0740:g}",
        zorder=5,
    )
    axis.axhline(MASS_MIN, color="#555555", lw=0.9, label=f"mass floor {MASS_MIN:g}")
    radii = np.concatenate(radius_span)
    masses = np.concatenate(mass_span)
    axis.set_xlim(float(radii.min()) - 0.4, float(radii.max()) + 0.4)
    axis.set_ylim(0.95, float(masses.max()) + 0.08)
    axis.set_xlabel(r"$R$ (km)")
    axis.set_ylabel(r"$M/M_\odot$")
    handles, labels = axis.get_legend_handles_labels()
    order = ["nucleonic", "hyperonic", "hybrid", "passes all four cuts"]
    ranked = sorted(
        zip(handles, labels),
        key=lambda item: order.index(item[1]) if item[1] in order else 10,
    )
    axis.legend(
        [item[0] for item in ranked],
        [item[1] for item in ranked],
        frameon=False,
        loc="center left",
        bbox_to_anchor=(1.02, 0.5),
    )
    figure.tight_layout()
    _save(figure, "mass_radius")
    return len(loaded)


def tidal(scored):
    figure, axis = plt.subplots(figsize=(7.0, 4.6))
    plotted = []
    omitted = []
    for row in scored:
        if row["Lambda_1.4"] == "undefined":
            omitted.append(row["id"])
            continue
        plotted.append(row)
        if row["pass_baseline"] == "true":
            continue
        axis.scatter(
            float(row["M_TOV"]),
            float(row["Lambda_1.4"]),
            s=22,
            color=FAMILY_COLOR[row["family"]],
            zorder=3,
        )
    for row in plotted:
        if row["pass_baseline"] != "true":
            continue
        axis.scatter(
            float(row["M_TOV"]),
            float(row["Lambda_1.4"]),
            s=46,
            marker="*",
            color="black",
            zorder=4,
        )
    for family in FAMILY_ORDER:
        axis.scatter([], [], s=22, color=FAMILY_COLOR[family], label=family)
    axis.scatter([], [], s=46, marker="*", color="black", label="passes all four cuts")
    axis.axhspan(LAMBDA_LO, LAMBDA_HI, color="#999999", alpha=0.25, label=r"$70$–$580$", zorder=0)
    axis.set_xlabel(r"$M_{\rm TOV}/M_\odot$")
    axis.set_ylabel(r"$\Lambda_{1.4}$")
    axis.legend(frameon=False, loc="upper right")
    figure.tight_layout()
    _save(figure, "tidal")
    if len(plotted) + len(omitted) != len(scored):
        raise RuntimeError("tidal points and omissions do not cover the scored models")
    return plotted, omitted


def pressure(scored, low_rows, high_rows, split_ratio):
    figure, axis = plt.subplots(figsize=(7.0, 4.8))
    passers = [row for row in scored if row["pass_baseline"] == "true"]
    ratios_14 = [float(row["n_c_1.4"]) / N0_FM3 for row in passers]
    ratios_207 = [float(row["n_c_2.07"]) / N0_FM3 for row in passers]
    xmin = split_ratio - 1.15
    xmax = max(ratios_207) + 0.45
    drawn = {"low": 0, "high": 0}
    for label, members in (("low", low_rows), ("high", high_rows)):
        first = True
        for row in members:
            density, log_p = _log_pressure(row["id"])
            ratio = density / N0_FM3
            if float(ratio[-1]) + 1e-8 < split_ratio:
                raise RuntimeError(f"id {row['id']} does not reach n_split")
            keep = (ratio >= xmin) & (ratio <= xmax)
            if np.count_nonzero(keep) < 2:
                raise RuntimeError(f"id {row['id']} has no pressure curve in the plotted window")
            axis.plot(
                ratio[keep],
                log_p[keep],
                color=GROUP_COLOR[label],
                lw=0.8,
                alpha=0.55,
                label=("low-mass-only" if label == "low" else "high-mass-only") if first else None,
            )
            first = False
            drawn[label] += 1
    axis.axvline(split_ratio, color="black", lw=1.3, linestyle="--", label=r"$n_{\rm split}$")
    for index, ratio in enumerate(ratios_14):
        axis.axvline(
            ratio,
            color="#009E73",
            lw=0.9,
            label=r"$n_c(1.4\,M_\odot)$ of baseline passers" if index == 0 else None,
        )
    for index, ratio in enumerate(ratios_207):
        axis.axvline(
            ratio,
            color="#009E73",
            lw=0.9,
            linestyle=":",
            label=r"$n_c(2.07\,M_\odot)$ of baseline passers" if index == 0 else None,
        )
    axis.set_xlim(xmin, xmax)
    axis.set_xlabel(r"$n/n_0$")
    axis.set_ylabel(r"$\log_{10}(P/\mathrm{dyn}\,\mathrm{cm}^{-2})$")
    axis.legend(frameon=False, loc="upper left")
    figure.tight_layout()
    _save(figure, "pressure_density")
    return drawn, ratios_14, ratios_207


def rejection_table(rows):
    selected = [row for row in rows if row["status"] in {"rejected_table", "failed"}]
    if sum(row["status"] == "rejected_table" for row in selected) != 53:
        raise RuntimeError("rejection table does not have 53 rejected tables")
    if sum(row["status"] == "failed" for row in selected) != 1:
        raise RuntimeError("rejection table does not have the one failed model")
    selected.sort(key=lambda row: (FAMILY_ORDER.index(row["family"]), int(row["id"])))
    fields = ["id", "name", "family", "nonmonotonic", "acausal", "error"]
    with REJECTION.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in selected:
            writer.writerow({key: row[key] for key in fields})
    return selected


def _captions(n_curves, n_plotted, n_omitted, n_low, n_high, split_ratio):
    text = "\n".join(
        [
            "Mass-radius. Sequences of the scored models. Color is the composition family. Black curves pass every baseline cut. The segments are the J0437 window at 1.418 solar masses and the J0740 window at 2.073 solar masses. The horizontal line is the mass floor, 2.01 solar masses.",
            "Tidal. Each point is Lambda(1.4) and M_TOV from the score file. The band is 70–580. "
            + (
                f"Every scored model has a defined Lambda(1.4); {n_plotted} points are drawn."
                if n_omitted == 0
                else f"{n_omitted} scored models have undefined Lambda(1.4) and are omitted; {n_plotted} points are drawn."
            ),
            f"Pressure. Curves are the {n_low} low-mass-only and {n_high} high-mass-only models. The dashed line is n/n0 = {split_ratio:.2f}. Solid and dotted green lines are the central densities at 1.4 and 2.07 solar masses of the models that pass every cut.",
            "Rejection table. One row for each table rejected as non-monotonic or acausal, and the one model whose integration failed. Flags and the error string are copied from the score file.",
            f"Drawn curves: mass-radius {n_curves}, tidal points {n_plotted}, pressure {n_low + n_high}.",
            "",
        ]
    )
    (FIGURES / "captions.txt").write_text(text, encoding="utf-8")


def main():
    _style()
    FIGURES.mkdir(parents=True, exist_ok=True)
    rows = _rows()
    scored = [row for row in rows if row["status"] == "scored"]
    if len(scored) != 55:
        raise RuntimeError(f"expected 55 scored models, found {len(scored)}")
    curve_ids = {path.stem for path in CURVES.glob("*.txt")}
    scored_ids = {row["id"] for row in scored}
    if curve_ids != scored_ids:
        raise RuntimeError("curve files and scored ids differ")
    split_ratio, split_density = _recorded_split()
    low_rows, high_rows = exclusive_groups(rows)
    if len(low_rows) != 22 or len(high_rows) != 15:
        raise RuntimeError("exclusive groups are not the recorded 22 and 15")
    n_curves = mass_radius(scored)
    plotted, omitted = tidal(scored)
    drawn, ratios_14, ratios_207 = pressure(scored, low_rows, high_rows, split_ratio)
    selected = rejection_table(rows)
    if n_curves != 55 or drawn["low"] != 22 or drawn["high"] != 15:
        raise RuntimeError("a figure did not draw the recorded number of curves")
    if set(row["id"] for row in selected) & scored_ids:
        raise RuntimeError("a scored model is in the rejection table")
    _captions(n_curves, len(plotted), len(omitted), 22, 15, split_ratio)
    lines = [
        f"mass_radius_curves {n_curves}",
        f"tidal_points {len(plotted)}",
        f"tidal_omitted {len(omitted)} {' '.join(omitted)}",
        f"pressure_low {drawn['low']}",
        f"pressure_high {drawn['high']}",
        f"n_split_n_over_n0 {split_ratio:.2f}",
        f"n_split_fm-3 {split_density:.8e}",
        "passer_n_c_1.4_over_n0 " + " ".join(f"{value:.6f}" for value in ratios_14),
        "passer_n_c_2.07_over_n0 " + " ".join(f"{value:.6f}" for value in ratios_207),
        f"rejection_rows {len(selected)}",
        "windows J0437 10.73-12.31 at 1.418; J0740 11.61-13.77 at 2.073; mass floor 2.01",
        "mass-radius windows are the baseline segments, not two-dimensional contours",
    ]
    CHECKS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(CHECKS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
