"""Step 5: SLy4 and APR against the CompOSE mass–radius table for the same file.

The reference columns are read from eos.mr. The CompOSE data sheet rounds
those masses and radii; it does not give Lambda(1.4). SLy4's sheet lists a
binary tidal number at mass ratio 0.8, and APR's sheet leaves the 1.4 solar
mass tidal entry empty. Those are not used as Lambda(1.4).
"""

from pathlib import Path

import numpy as np

from solver.compose_io import read_compose, write_table
from solver.eos import make_eos, read_table
from solver.sequence import stellar_quantities

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "SLy4": ROOT / "data" / "compose" / "SLY4",
    "APR": ROOT / "data" / "compose" / "APR",
}
# Rounded values printed in each CompOSE eos.pdf neutron-star table.
SHEET = {
    "SLy4": {"M_max": 2.06, "R_Mmax": 10.02, "R_1.4": 11.7},
    "APR": {"M_max": 2.19, "R_Mmax": 9.97, "R_1.4": 11.37},
}


def _mass_radius(path):
    mass = []
    radius = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        text = line.split("#", 1)[0].strip()
        if not text:
            continue
        radius_km, mass_msun = (float(item) for item in text.split()[:2])
        mass.append(mass_msun)
        radius.append(radius_km)
    mass = np.asarray(mass)
    radius = np.asarray(radius)
    order = np.argsort(mass)
    return mass[order], radius[order]


def _reference(path):
    mass, radius = _mass_radius(path)
    peak = int(np.argmax(mass))
    stable_mass = mass[: peak + 1]
    stable_radius = radius[: peak + 1]
    if np.any(np.diff(stable_mass) <= 0):
        keep = np.ones(len(stable_mass), dtype=bool)
        keep[1:] = np.diff(stable_mass) > 0
        stable_mass = stable_mass[keep]
        stable_radius = stable_radius[keep]
    radius_14 = float(np.interp(1.4, stable_mass, stable_radius))
    return {
        "M_max": float(mass[peak]),
        "R_Mmax": float(radius[peak]),
        "R_1.4": radius_14,
    }


def _sheet_matches(name, reference):
    """The data sheet rounds the eos.mr sequence. R at the maximum is the coarsest entry."""
    sheet = SHEET[name]
    if abs(reference["M_max"] - sheet["M_max"]) > 0.01:
        raise RuntimeError(f"{name} eos.mr maximum mass is not the data-sheet value")
    if abs(reference["R_Mmax"] - sheet["R_Mmax"]) > 0.03:
        raise RuntimeError(f"{name} eos.mr radius at maximum mass is not the data-sheet value")
    if abs(reference["R_1.4"] - sheet["R_1.4"]) > 0.01:
        raise RuntimeError(f"{name} eos.mr radius at 1.4 solar masses is not the data-sheet value")


def _convert_and_reread(name, directory):
    n_values, pressure, energy, neutron_mass = read_compose(directory)
    table_path = directory / "table_nPe.txt"
    write_table(table_path, n_values, pressure, energy)
    eos = read_table(table_path)
    if eos.crust_attached:
        raise RuntimeError(f"{name} already reaches the outer crust but a crust was spliced")
    if not (
        np.allclose(eos.n, n_values)
        and np.allclose(eos.pressure, pressure)
        and np.allclose(eos.eps, energy)
    ):
        raise RuntimeError(f"{name} three-column file was not read back unchanged")
    return eos, neutron_mass, n_values, pressure, energy


def _join_report(n_values, pressure, energy):
    """Splice the SLy4 crust onto APR above the Douchin & Haensel crust bottom.

    The original APR crust is that SLy4 crust, so the last attached row is
    compared with APR at the same density. The step up to the next APR row is
    the rise already present in APR across that density gap.
    """
    core = n_values >= 7.5959e-2
    spliced = make_eos(n_values[core], pressure[core], energy[core])
    if not spliced.crust_attached:
        raise RuntimeError("the truncated APR table did not receive a crust")
    first_core = int(np.searchsorted(spliced.n, n_values[core][0]))
    if first_core < 2 or first_core >= len(spliced.n):
        raise RuntimeError("the spliced APR table has no crust–core boundary")
    left = first_core - 1
    rows = []
    for index in range(left - 1, first_core + 2):
        rows.append(
            (
                float(spliced.n[index]),
                float(spliced.pressure[index]),
                float(spliced.eps[index]),
                "crust" if index < first_core else "core",
            )
        )
    original_p = float(np.exp(np.interp(np.log(spliced.n[left]), np.log(n_values), np.log(pressure))))
    original_e = float(np.exp(np.interp(np.log(spliced.n[left]), np.log(n_values), np.log(energy))))
    p_vs_original = (float(spliced.pressure[left]) - original_p) / original_p
    e_vs_original = (float(spliced.eps[left]) - original_e) / original_e
    p_rise = (spliced.pressure[first_core] - spliced.pressure[left]) / spliced.pressure[first_core]
    original_rise_p = float(
        np.exp(np.interp(np.log(spliced.n[first_core]), np.log(n_values), np.log(pressure)))
    )
    original_left_p = original_p
    original_rise = (original_rise_p - original_left_p) / original_rise_p
    increasing = (
        spliced.pressure[first_core] > spliced.pressure[left]
        and spliced.eps[first_core] > spliced.eps[left]
    )
    return rows, p_vs_original, e_vs_original, float(p_rise), float(original_rise), increasing


def _run(name, eos):
    result = stellar_quantities(eos, count=48)
    star = result["star_1_4"]
    if star is None:
        raise RuntimeError(f"{name} does not reach 1.4 solar masses")
    curve = result["R_M"]
    return {
        "M_TOV": float(result["M_TOV_Msun"]),
        "R_1.4": float(star.radius_km),
        "Lambda_1.4": float(star.lambda_dimless),
        "R_Mmax": float(curve[-1, 1]),
        "n_1.4": float(star.n_c),
    }


def main():
    converted = {}
    for name, directory in MODELS.items():
        converted[name] = _convert_and_reread(name, directory)
    join_rows, p_vs_original, e_vs_original, p_rise, original_rise, increasing = _join_report(
        *converted["APR"][2:]
    )
    print("APR crust join, last crust points then first core points")
    for n_b, pressure, energy, side in join_rows:
        print(f"  {side:5s} n={n_b:.6e} P={pressure:.6e} eps={energy:.6e}")
    print(f"last crust point versus APR pressure {p_vs_original:.4e}")
    print(f"last crust point versus APR energy density {e_vs_original:.4e}")
    print(f"pressure rise into the core row {p_rise:.4e}")
    print(f"APR pressure rise across the same densities {original_rise:.4e}")
    print(f"join increasing {str(increasing).lower()}")
    # Haensel & Potekhin quote a maximum 2.9% pressure residual for this fit.
    if not increasing or abs(p_vs_original) > 0.03 or abs(e_vs_original) > 0.01:
        raise RuntimeError("APR crust–core join does not follow the original table")
    if abs(p_rise - original_rise) > 0.02:
        raise RuntimeError("the pressure step at the APR join is not the original table's step")

    lines = [
        "Reference: CompOSE eos.mr for the same file. Differences are solver minus that table.",
        "The data sheets round the same sequences and do not list Lambda(1.4).",
        "SLy4 sheet: Mmax 2.06 Msun, R_Mmax 10.02 km, R_1.4 11.7 km; binary tidal number 396 at q=0.8.",
        "APR sheet: Mmax 2.19 Msun, R_Mmax 9.97 km, R_1.4 11.37 km; Lambda(1.4) not given.",
        "model quantity solver CompOSE_eos.mr difference",
    ]
    tolerances = {"M_TOV": 0.0, "R_1.4": 0.0, "R_Mmax": 0.0}
    for name, directory in MODELS.items():
        eos = converted[name][0]
        reference = _reference(directory / "eos.mr")
        _sheet_matches(name, reference)
        solved = _run(name, eos)
        pairs = (("M_TOV", "M_max"), ("R_1.4", "R_1.4"), ("R_Mmax", "R_Mmax"))
        for key, ref_key in pairs:
            diff = solved[key] - reference[ref_key]
            tolerances[key] = max(tolerances[key], abs(diff))
            lines.append(
                f"{name} {key} {solved[key]:.6f} {reference[ref_key]:.6f} {diff:.6e}"
            )
        lines.append(f"{name} Lambda_1.4 {solved['Lambda_1.4']:.6f} not_in_table")
    lines.append(f"tolerance_M_TOV_Msun {tolerances['M_TOV']:.6e}")
    lines.append(f"tolerance_R_1.4_km {tolerances['R_1.4']:.6e}")
    lines.append(f"tolerance_R_Mmax_km {tolerances['R_Mmax']:.6e}")
    lines.append("tolerance_Lambda_1.4 not_set")
    text = "\n".join(lines) + "\n"
    out = ROOT / "results" / "step5_sly_apr.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(text, end="")
    print("step 5 check passed")


if __name__ == "__main__":
    main()
