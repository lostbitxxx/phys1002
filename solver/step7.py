"""Step 7: three one-rule swaps and the baseline n_split.

The 90% mass floor and the J0437 radius window are percentiles of the
Zenodo releases named in protocol.md. This script reads those files.
It does not substitute a Gaussian or the printed 95.4% mass bound.
"""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from solver.compose_io import read_compose
from solver.constants import MEV_FM3_ERG_CM3, N0_FM3
from solver.eos import make_eos
from solver.score_catalog import leave_one_out
from solver.sequence import stable_branch, star_at_mass

ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "results" / "scores.csv"
DATA = ROOT / "data" / "catalog"
ZENODO = ROOT / "data" / "zenodo"
OUT = ROOT / "results" / "step7_swaps.txt"
DETAIL = ROOT / "results" / "step7_passes.csv"
DITTMANN_CACHE = ROOT / "results" / "step7_dittmann.json"
FONSECA_NPZ = ZENODO / "gridPDFs.J0740+6620.ModelAveraged.npz"
CHOUDHURY_SAMPLES = (
    ZENODO
    / "posterior_samples_and_MR_contours"
    / "J0437_CST_PDT_3C50_BKG_AGN_smooth_3sigma_hiMN_lowXPSI_outputs"
    / "nlive20000_expf3.3_noCONST_noMM_tol0.1post_equal_weights.dat"
)

MASS_DITTMANN = 2.08
R_DITTMANN = (11.79, 15.01)
R_J0740_90 = (11.15, 14.75)
MASS_ROMANI = 2.18
MASS_J0437 = 1.418
MASS_J0740 = 2.073
GAP = 0.1
GRID_STEP = 0.05
WORKERS = 8


def _number(text):
    if text in {"", "undefined"}:
        return None
    return float(text)


def _inside(value, low, high):
    return value is not None and low <= value <= high


def percentile_from_grid(x_values, pdf, probability):
    """Mass where the trapezoidal CDF of a tabulated pdf equals probability."""
    x_values = np.asarray(x_values, dtype=float)
    pdf = np.asarray(pdf, dtype=float)
    pieces = 0.5 * (pdf[:-1] + pdf[1:]) * np.diff(x_values)
    cumulative = np.concatenate([[0.0], np.cumsum(pieces)])
    cumulative /= cumulative[-1]
    return float(np.interp(probability, cumulative, x_values))


def fonseca_mass_floor():
    archive = np.load(FONSECA_NPZ, allow_pickle=True)
    grid = archive["grid_PDF_data"].item()
    # M1 is the pulsar. M2 peaks near 0.25 solar masses and is the companion.
    return percentile_from_grid(grid["M1"], grid["pdf_M1"], 0.05)


def choudhury_radius_window():
    if not CHOUDHURY_SAMPLES.is_file():
        raise FileNotFoundError(CHOUDHURY_SAMPLES)
    samples = np.loadtxt(CHOUDHURY_SAMPLES)
    radius = samples[:, 1]
    low, high = np.quantile(radius, [0.05, 0.95], method="linear")
    median = float(np.quantile(radius, 0.5, method="linear"))
    edge_16 = float(np.quantile(radius, 0.16, method="linear"))
    edge_84 = float(np.quantile(radius, 0.84, method="linear"))
    return {
        "n_samples": int(radius.size),
        "radius_05": float(low),
        "radius_95": float(high),
        "radius_50": median,
        "radius_16": edge_16,
        "radius_84": edge_84,
    }


def _dittmann_one(model_id):
    n_values, pressure, energy, _neutron_mass = read_compose(DATA / str(model_id))
    eos = make_eos(n_values, pressure, energy)
    branch = stable_branch(eos, count=48)
    star = star_at_mass(eos, branch, MASS_DITTMANN)
    radius = None if star is None else float(star.radius_km)
    return str(model_id), radius, float(branch[-1].mass_msun)


def dittmann_radii(rows):
    cached = {}
    if DITTMANN_CACHE.is_file():
        cached = json.loads(DITTMANN_CACHE.read_text(encoding="utf-8"))
    needed = []
    for row in rows:
        if row["status"] != "scored":
            continue
        mass = float(row["M_TOV"])
        if mass < MASS_DITTMANN:
            cached[row["id"]] = {"radius_km": None, "reason": "below 2.08"}
            continue
        if row["id"] not in cached:
            needed.append(int(row["id"]))
    if needed:
        with ProcessPoolExecutor(max_workers=WORKERS) as pool:
            for model_id, radius, recomputed_mass in pool.map(_dittmann_one, needed):
                cached[model_id] = {
                    "radius_km": radius,
                    "recomputed_M_TOV": recomputed_mass,
                }
                DITTMANN_CACHE.write_text(json.dumps(cached, indent=2), encoding="utf-8")
    return cached


def _log_pressure(model_id):
    n_values, pressure, energy, _neutron_mass = read_compose(DATA / str(model_id))
    eos = make_eos(n_values, pressure, energy)
    log_p = np.log10(eos.pressure * MEV_FM3_ERG_CM3)
    return eos.n, log_p


def exclusive_groups(rows):
    low, high = [], []
    for row in rows:
        if row["status"] != "scored":
            continue
        low_fail = row["pass_j0437"] != "true" or row["pass_tidal"] != "true"
        high_fail = row["pass_mass"] != "true" or row["pass_j0740"] != "true"
        passes_high = row["pass_mass"] == "true" and row["pass_j0740"] == "true"
        passes_low = row["pass_j0437"] == "true" and row["pass_tidal"] == "true"
        if low_fail and passes_high:
            low.append(row)
        if high_fail and passes_low:
            high.append(row)
    return low, high


def n_split(low_rows, high_rows):
    if not low_rows or not high_rows:
        return {"defined": False, "reason": "one exclusive group is empty"}
    curves = {}
    for row in low_rows + high_rows:
        curves[row["id"]] = _log_pressure(row["id"])
    limit = 0.0
    for n_values, _log_p in curves.values():
        limit = max(limit, float(n_values[-1] / N0_FM3))
    grid = np.round(np.arange(GRID_STEP, limit + GRID_STEP * 0.5, GRID_STEP), 10)

    def values_at(members, n_target):
        found = []
        for row in members:
            n_values, log_p = curves[row["id"]]
            if n_target < n_values[0] or n_target > n_values[-1]:
                continue
            found.append(float(np.interp(n_target, n_values, log_p)))
        return found

    report = []
    chosen = None
    for ratio in grid:
        n_target = float(ratio) * N0_FM3
        low_values = values_at(low_rows, n_target)
        high_values = values_at(high_rows, n_target)
        if not low_values or not high_values:
            continue
        low_median = float(np.median(low_values))
        high_median = float(np.median(high_values))
        gap = abs(low_median - high_median)
        low_span = (min(low_values), max(low_values))
        high_span = (min(high_values), max(high_values))
        disjoint = low_span[1] < high_span[0] or high_span[1] < low_span[0]
        point = {
            "n_over_n0": float(ratio),
            "n_fm3": n_target,
            "n_low": len(low_values),
            "n_high": len(high_values),
            "gap": gap,
            "disjoint": disjoint,
            "low_median": low_median,
            "high_median": high_median,
        }
        qualifies = gap >= GAP and disjoint
        if qualifies or (chosen is None and gap >= GAP * 0.5):
            report.append(point)
        if qualifies and chosen is None:
            chosen = point
            # Keep the previous stored point, if any, for the check below.
            break
    if chosen is None:
        return {"defined": False, "reason": "no grid point has a 0.1 gap and disjoint ranges", "checked_tail": report[-3:]}
    previous_ratio = round(chosen["n_over_n0"] - GRID_STEP, 10)
    previous = None
    if previous_ratio >= GRID_STEP:
        n_target = previous_ratio * N0_FM3
        low_values = values_at(low_rows, n_target)
        high_values = values_at(high_rows, n_target)
        if low_values and high_values:
            low_median = float(np.median(low_values))
            high_median = float(np.median(high_values))
            gap = abs(low_median - high_median)
            low_span = (min(low_values), max(low_values))
            high_span = (min(high_values), max(high_values))
            disjoint = low_span[1] < high_span[0] or high_span[1] < low_span[0]
            previous = {
                "n_over_n0": previous_ratio,
                "gap": gap,
                "disjoint": disjoint,
                "qualifies": gap >= GAP and disjoint,
            }
    return {
        "defined": True,
        "chosen": chosen,
        "previous": previous,
        "n_low_group": len(low_rows),
        "n_high_group": len(high_rows),
    }


def _with_passes(row, tidal, mass, j0437, j0740):
    updated = dict(row)
    updated["pass_tidal"] = "true" if tidal else "false"
    updated["pass_mass"] = "true" if mass else "false"
    updated["pass_j0437"] = "true" if j0437 else "false"
    updated["pass_j0740"] = "true" if j0740 else "false"
    updated["pass_baseline"] = "true" if tidal and mass and j0437 and j0740 else "false"
    return updated


def apply_swaps(rows, radii, mass_floor_90, radius_j0437_90):
    swapped = {"dittmann": [], "romani": [], "ninety": []}
    details = []
    for row in rows:
        if row["status"] != "scored":
            continue
        mass = float(row["M_TOV"])
        tidal = row["pass_tidal"] == "true"
        j0437 = row["pass_j0437"] == "true"
        j0740 = row["pass_j0740"] == "true"
        mass_pass = row["pass_mass"] == "true"
        radius_208 = radii[row["id"]]["radius_km"]
        dittmann_j0740 = _inside(radius_208, *R_DITTMANN)
        romani_mass = mass >= MASS_ROMANI
        radius_2073 = _number(row["R_2.073"])
        radius_1418 = _number(row["R_1.418"])
        ninety_mass = mass >= mass_floor_90
        ninety_j0740 = mass >= 2.07 and mass >= MASS_J0740 and _inside(radius_2073, *R_J0740_90)
        ninety_j0437 = mass >= MASS_J0437 and _inside(radius_1418, *radius_j0437_90)
        swapped["dittmann"].append(_with_passes(row, tidal, mass_pass, j0437, dittmann_j0740))
        swapped["romani"].append(_with_passes(row, tidal, romani_mass, j0437, j0740))
        swapped["ninety"].append(_with_passes(row, tidal, ninety_mass, ninety_j0437, ninety_j0740))
        details.append(
            {
                "id": row["id"],
                "name": row["name"],
                "family": row["family"],
                "R_2.08": "" if radius_208 is None else f"{radius_208:.8e}",
                "pass_j0740_dittmann": "true" if dittmann_j0740 else "false",
                "pass_mass_romani": "true" if romani_mass else "false",
                "pass_mass_90": "true" if ninety_mass else "false",
                "pass_j0437_90": "true" if ninety_j0437 else "false",
                "pass_j0740_90": "true" if ninety_j0740 else "false",
            }
        )
    return swapped, details


def _assert_one_rule(baseline_rows, swapped_rows, allowed):
    by_id = {row["id"]: row for row in swapped_rows}
    keys = ("pass_tidal", "pass_mass", "pass_j0437", "pass_j0740")
    for row in baseline_rows:
        if row["status"] != "scored":
            continue
        other = by_id[row["id"]]
        changed = [key for key in keys if row[key] != other[key]]
        if any(key not in allowed for key in changed):
            raise RuntimeError(f"id {row['id']} changed {changed}, allowed {allowed}")


def _hand_table(rows):
    families = ("nucleonic", "hyperonic", "hybrid")
    hand = {family: {"tidal": 0, "mass": 0, "J0437": 0, "J0740": 0} for family in families}
    for row in rows:
        flags = [
            ("tidal", row["pass_tidal"] == "true"),
            ("mass", row["pass_mass"] == "true"),
            ("J0437", row["pass_j0437"] == "true"),
            ("J0740", row["pass_j0740"] == "true"),
        ]
        missed = [name for name, passed in flags if not passed]
        if len(missed) == 1:
            hand[row["family"]][missed[0]] += 1
    return hand


def _count_block(name, rows):
    table, overlap, baseline, scored = leave_one_out(rows)
    hand = _hand_table(rows)
    if hand != table:
        raise RuntimeError(f"{name}: the two leave-one-out additions disagree")
    lines = [
        f"swap {name}",
        "family scored baseline fail_only_tidal fail_only_mass fail_only_J0437 fail_only_J0740 both_J0437_and_tidal",
    ]
    for family in ("nucleonic", "hyperonic", "hybrid"):
        counts = table[family]
        lines.append(
            f"{family} {scored[family]} {baseline[family]} "
            f"{counts['tidal']} {counts['mass']} {counts['J0437']} {counts['J0740']} {overlap[family]}"
        )
    return lines


def _location(n_fm3, n_low, n_high):
    if n_fm3 < n_low:
        return "below the 1.4 density"
    if n_fm3 <= n_high:
        return "between the 1.4 density and the 2.07 density"
    return "above the 2.07 density"


def main():
    rows = list(csv.DictReader(SCORES.open(encoding="utf-8")))
    mass_floor = fonseca_mass_floor()
    radii = dittmann_radii(rows)
    low_rows, high_rows = exclusive_groups(rows)
    split = n_split(low_rows, high_rows)
    window = choudhury_radius_window()
    # The headline 68% radius is 11.36 +0.95 / -0.63 km. The same samples must
    # recover that interval before the 5th and 95th percentiles are used.
    if abs(window["radius_16"] - 10.73) > 0.05 or abs(window["radius_84"] - 12.31) > 0.05:
        raise RuntimeError(
            "Choudhury 16th/84th percentiles "
            f"{window['radius_16']:.4f}/{window['radius_84']:.4f} "
            "do not reproduce the printed 10.73–12.31 km window"
        )
    swapped, details = apply_swaps(
        rows,
        radii,
        mass_floor,
        (window["radius_05"], window["radius_95"]),
    )
    scored = [row for row in rows if row["status"] == "scored"]
    _assert_one_rule(scored, swapped["dittmann"], {"pass_j0740"})
    _assert_one_rule(scored, swapped["romani"], {"pass_mass"})
    _assert_one_rule(scored, swapped["ninety"], {"pass_mass", "pass_j0437", "pass_j0740"})

    lines = [
        "Step 7. Each swap changes one rule. Counts use the 55 scored models.",
        f"Fonseca 5th percentile of pdf_M1, trapezoidal CDF: {mass_floor:.8e} Msun",
        "Source: Zenodo 10.5281/zenodo.4773599 gridPDFs.J0740+6620.ModelAveraged.npz",
        (
            "Choudhury equal-weight radius percentiles, column 2, linear quantile: "
            f"5th {window['radius_05']:.8e} km, 95th {window['radius_95']:.8e} km, "
            f"N={window['n_samples']}"
        ),
        "Source: Zenodo 10.5281/zenodo.12703175 headline post_equal_weights.dat",
        (
            "Same samples, 16th/50th/84th: "
            f"{window['radius_16']:.8e} / {window['radius_50']:.8e} / {window['radius_84']:.8e} km"
        ),
        "Dittmann radius is reintegrated at 2.08 Msun. A model below 2.08 fails that cut.",
        "Romani requires M_TOV >= 2.18 Msun in addition to the 2.01 floor.",
        "The 90% J0740 window is 11.15–14.75 km at the stored R(2.073).",
        "",
    ]
    lines.extend(_count_block("dittmann", swapped["dittmann"]))
    flipped = [
        row["id"]
        for row in scored
        if (row["pass_j0740"] == "true")
        != (next(item for item in swapped["dittmann"] if item["id"] == row["id"])["pass_j0740"] == "true")
    ]
    lines.append(
        "Dittmann changes the J0740 bit for ids "
        + (", ".join(flipped) if flipped else "none")
        + ". Those models already fail both J0437 and the tidal cut, so the exactly-one counts stay the same."
    )
    lines.append("")
    lines.extend(_count_block("romani", swapped["romani"]))
    lines.append("")
    lines.extend(_count_block("ninety", swapped["ninety"]))
    lines.append("")
    lines.append(
        f"n_split groups: low-mass-only {len(low_rows)}, high-mass-only {len(high_rows)}"
    )
    if not split["defined"]:
        lines.append(f"n_split undefined: {split['reason']}")
    else:
        chosen = split["chosen"]
        lines.append(
            f"n_split n/n0 {chosen['n_over_n0']:.2f} "
            f"n {chosen['n_fm3']:.8e} fm^-3 "
            f"gap {chosen['gap']:.6f} disjoint {str(chosen['disjoint']).lower()} "
            f"models {chosen['n_low']}/{chosen['n_high']}"
        )
        previous = split["previous"]
        if previous is None:
            lines.append("previous grid point is below the first grid value")
        else:
            lines.append(
                f"previous n/n0 {previous['n_over_n0']:.2f} "
                f"gap {previous['gap']:.6f} disjoint {str(previous['disjoint']).lower()} "
                f"qualifies {str(previous['qualifies']).lower()}"
            )
            if previous["qualifies"]:
                raise RuntimeError("the grid point before n_split also qualifies")
        passers = [row for row in scored if row["pass_baseline"] == "true"]
        locations = []
        for row in passers:
            n_low = float(row["n_c_1.4"])
            n_high = float(row["n_c_2.07"])
            place = _location(chosen["n_fm3"], n_low, n_high)
            locations.append(place)
            lines.append(
                f"passer {row['id']} {row['name']} "
                f"n_c(1.4) {n_low:.8e} n_c(2.07) {n_high:.8e} {place}"
            )
        if len(set(locations)) == 1:
            lines.append(f"all passers agree: {locations[0]}")
        else:
            lines.append("passers do not agree on one location")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with DETAIL.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(details[0]))
        writer.writeheader()
        writer.writerows(details)
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
