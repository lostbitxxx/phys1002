"""Step-4 check: the script accepts a table and returns the four quantities.

The constant-density star is compared with the Schwarzschild interior solution.
The polytrope is not a published neutron-star model. The crust check compares
one row of Douchin & Haensel (2001) Table 3 with the Haensel & Potekhin (2004)
fit of that SLy equation of state.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from solver.constants import M_SUN_KM, assert_conversions, mev_to_km2
from solver.eos import make_eos
from solver.sequence import stellar_quantities
from solver.sly4_crust import pressure_dyn_cm2, rho_g_cm3
from solver.tov import integrate_star


class _ConstantDensity:
    """Incompressible EOS. Pressure and energy density are MeV fm^-3."""

    def __init__(self, eps_mev, p_surface_mev):
        self.eps = eps_mev
        self.p_surface = p_surface_mev
        self.p_max = 1e300
        self.crust_attached = False
        self.nonmonotonic = False
        self.acausal = False

    def eps_of_p(self, pressure):
        return self.eps

    def n_of_p(self, pressure):
        return np.nan

    def cs2_of_p(self, pressure):
        return np.inf


def check_constant_density():
    radius_km = 12.0
    compactness = 0.15
    mass_km = compactness * radius_km
    eps_km2 = 3.0 * mass_km / (4.0 * np.pi * radius_km**3)
    root = np.sqrt(1.0 - 2.0 * compactness)
    p_c_km2 = eps_km2 * (1.0 - root) / (3.0 * root - 1.0)
    eps_mev = eps_km2 / mev_to_km2(1.0)
    p_c_mev = p_c_km2 / mev_to_km2(1.0)
    eos = _ConstantDensity(eps_mev, p_c_mev * 1e-10)
    star = integrate_star(eos, p_c_mev)
    if star is None:
        raise RuntimeError("constant-density integration did not reach the surface")
    mass_expected = mass_km / M_SUN_KM
    mass_error = abs(star.mass_msun - mass_expected) / mass_expected
    radius_error = abs(star.radius_km - radius_km) / radius_km
    if mass_error > 2e-3 or radius_error > 2e-3:
        raise RuntimeError(
            f"constant-density star missed the analytic solution: "
            f"mass error {mass_error:.3e}, radius error {radius_error:.3e}"
        )
    if not np.isfinite(star.lambda_dimless) or star.lambda_dimless <= 0.0:
        raise RuntimeError("constant-density tidal deformability is not positive")
    # Chan, Chan & Leung, Phys. Rev. D 91, 044017 (2015), eq. (37),
    # through compactness to the sixth power. That paper states that this
    # truncation stays within 1% for compactness below 0.3.
    c = compactness
    series = (1.0 - 2.0 * c) ** 2 * (
        0.75
        - (9.0 / 7.0) * c
        + (121.0 / 294.0) * c**2
        - (479.0 / 11319.0) * c**3
        - (196375.0 / 1030029.0) * c**4
        - (10670812.0 / 21630609.0) * c**5
        - (32621700682.0 / 28314467181.0) * c**6
    )
    k2 = 1.5 * star.lambda_dimless * c**5
    tidal_error = abs(k2 - series) / series
    if tidal_error > 1e-3:
        raise RuntimeError(f"constant-density Love number missed the series: error {tidal_error:.3e}")
    return mass_error, radius_error, star.lambda_dimless


def check_crust_point():
    """Douchin & Haensel (2001) Table 3, first inner-crust row, neutron drip."""
    n_drip = 2.0905e-4
    rho_published = 3.4951e11
    p_published = 6.2150e29
    rho = float(rho_g_cm3(n_drip))
    pressure = float(pressure_dyn_cm2(rho))
    rho_error = abs(rho - rho_published) / rho_published
    p_error = abs(pressure - p_published) / p_published
    # The published fit residual on pressure is 1–2%, and 2.9% at one outer-crust interface.
    if rho_error > 0.05 or p_error > 0.05:
        raise RuntimeError(
            f"SLy crust fit missed the Douchin & Haensel drip point: "
            f"density error {rho_error:.3e}, pressure error {p_error:.3e}"
        )
    return rho_error, p_error


def _polytrope_rows():
    """Causal P = K ε^2 table that already includes the outer crust, so no splice is applied."""
    eps = np.geomspace(1e-6, 800.0, 80)
    pressure = 0.02 * eps**2 / 50.0
    # Rest-mass density is only a label here. n stays increasing and the table
    # reaches the outer-crust threshold, which is what this check needs.
    n = eps / 940.0
    return n, pressure, eps


def check_table_script():
    n, pressure, eps = _polytrope_rows()
    bare = make_eos(n, pressure, eps)
    if bare.crust_attached:
        raise RuntimeError("a table that already reaches the outer crust was spliced")
    result = stellar_quantities(bare, count=24)
    star = result["star_1_4"]
    heavy = result["star_2_07"]
    if star is None or heavy is None:
        raise RuntimeError("the polytrope does not reach 1.4 and 2.07 solar masses")
    if abs(star.mass_msun - 1.4) > 1e-3 or abs(heavy.mass_msun - 2.07) > 2e-3:
        raise RuntimeError(
            f"target masses were missed: {star.mass_msun:.6f}, {heavy.mass_msun:.6f}"
        )
    values = (
        result["M_TOV_Msun"],
        star.lambda_dimless,
        star.n_c,
        heavy.n_c,
    )
    if not all(np.isfinite(values)) or result["M_TOV_Msun"] < 2.07:
        raise RuntimeError(f"polytrope quantities are not usable: {values}")
    if result["R_M"].shape[1] != 3 or np.any(np.diff(result["R_M"][:, 0]) <= 0):
        raise RuntimeError("R(M) is not an increasing mass curve")

    core = n > 0.1
    spliced = make_eos(n[core], pressure[core], eps[core])
    if not spliced.crust_attached or spliced.n[0] > 1e-4:
        raise RuntimeError("a core-only table did not receive the SLy4 crust")
    from_pressure = make_eos(n[core], pressure[core])
    if (
        not from_pressure.crust_attached
        or not np.all(np.isfinite(from_pressure.eps))
        or np.any(np.diff(from_pressure.eps) <= 0)
    ):
        raise RuntimeError("a P(n) core table did not rebuild a rising energy density")

    with tempfile.TemporaryDirectory() as directory:
        table_path = Path(directory) / "polytrope.txt"
        curve_path = Path(directory) / "polytrope_RM.txt"
        rows = np.column_stack([n, pressure, eps])
        np.savetxt(table_path, rows, header="n_fm-3 P_MeV_fm-3 eps_MeV_fm-3")
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "solver.run_table",
                str(table_path),
                "--rm-out",
                str(curve_path),
                "--count",
                "24",
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=Path(__file__).resolve().parents[1],
        )
        text = completed.stdout
        required = ("M_TOV_Msun", "Lambda_1.4", "n_c_1.4_fm-3", "n_c_2.07_fm-3")
        missing = [
            name
            for name in required
            if name not in text or "undefined" in text.split(name, 1)[1].splitlines()[0]
        ]
        if missing or not curve_path.exists():
            raise RuntimeError(f"table script did not write the four quantities: {missing}")
    return result["M_TOV_Msun"], star.lambda_dimless, star.n_c, heavy.n_c


def main():
    assert_conversions()
    mass_error, radius_error, tidal = check_constant_density()
    rho_error, p_error = check_crust_point()
    maximum, lambda_14, n_14, n_207 = check_table_script()
    print(f"constant-density mass error {mass_error:.3e}")
    print(f"constant-density radius error {radius_error:.3e}")
    print(f"constant-density Lambda {tidal:.6e}")
    print(f"SLy drip density error {rho_error:.3e}")
    print(f"SLy drip pressure error {p_error:.3e}")
    print(f"polytrope M_TOV {maximum:.6e}")
    print(f"polytrope Lambda_1.4 {lambda_14:.6e}")
    print(f"polytrope n_c_1.4 {n_14:.6e}")
    print(f"polytrope n_c_2.07 {n_207:.6e}")
    print("step 4 check passed")


if __name__ == "__main__":
    main()
