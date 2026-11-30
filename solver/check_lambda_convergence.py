"""Lambda(1.4) resolution convergence on the CompOSE SLy4 and APR tables.

No published Lambda(1.4) is used. The catalog defaults are rtol=1e-8,
atol=1e-10, max_step=0.25, and 48 central-pressure samples. This script
(1) varies the DOP853 controls on the 1.4 solar-mass star found at default
resolution, and (2) repeats the default ODE settings with 96 samples.
"""

from pathlib import Path

from solver.check_step5 import MODELS, _convert_and_reread
from solver.sequence import stellar_quantities, star_at_mass, stable_branch
from solver.tov import integrate_star

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "lambda_convergence.txt"

DEFAULT = {"rtol": 1e-8, "atol": 1e-10, "max_step": 0.25}
ODE_SETTINGS = [
    ("loose", {"rtol": 1e-6, "atol": 1e-8, "max_step": 0.50}),
    ("default", dict(DEFAULT)),
    ("tight", {"rtol": 1e-10, "atol": 1e-12, "max_step": 0.10}),
    ("tighter", {"rtol": 1e-10, "atol": 1e-12, "max_step": 0.05}),
]


def main():
    lines = [
        "Lambda(1.4) resolution convergence for CompOSE SLy4 and APR.",
        "No published Lambda(1.4) is used as a reference.",
        "Catalog scores use ODE setting 'default' and count=48.",
        "ODE tests reintegrate the 1.4 Msun star at the default central pressure.",
        "model test setting Lambda_1.4 R_1.4 dLambda_vs_tighter",
    ]
    abs_shifts = []
    for name, directory in MODELS.items():
        print(f"loading {name}", flush=True)
        eos, _, _, _, _ = _convert_and_reread(name, directory)
        print(f"  default sequence", flush=True)
        branch = stable_branch(eos, count=48, integrate_kwargs=DEFAULT)
        star0 = star_at_mass(eos, branch, 1.4, integrate_kwargs=DEFAULT)
        if star0 is None:
            raise RuntimeError(f"{name} has no 1.4 solar-mass star")
        p_c = star0.p_c_mev
        ode_rows = []
        for label, kwargs in ODE_SETTINGS:
            print(f"  ODE {label}", flush=True)
            star = integrate_star(eos, p_c, **kwargs)
            if star is None or not (star.lambda_dimless == star.lambda_dimless):
                raise RuntimeError(f"{name} {label} failed")
            ode_rows.append((label, float(star.lambda_dimless), float(star.radius_km)))
        tighter_lam = ode_rows[-1][1]
        for label, lam, radius in ode_rows:
            diff = lam - tighter_lam
            lines.append(
                f"{name} ode {label} {lam:.8f} {radius:.8f} {diff:.6e}"
            )
        default_lam = next(row[1] for row in ode_rows if row[0] == "default")
        abs_shifts.append(abs(default_lam - tighter_lam))

        print(f"  count=96", flush=True)
        result96 = stellar_quantities(eos, count=96, integrate_kwargs=DEFAULT)
        star96 = result96["star_1_4"]
        if star96 is None:
            raise RuntimeError(f"{name} count=96 has no 1.4 solar-mass star")
        d_count = float(star96.lambda_dimless) - default_lam
        lines.append(
            f"{name} count96 default_ode {float(star96.lambda_dimless):.8f} "
            f"{float(star96.radius_km):.8f} {d_count:.6e}"
        )
        abs_shifts.append(abs(d_count))
        lines.append(
            f"{name} summary default_Lambda {default_lam:.8f} "
            f"tighter_Lambda {tighter_lam:.8f} "
            f"abs_diff_ode {abs(default_lam - tighter_lam):.6e} "
            f"abs_diff_count96 {abs(d_count):.6e}"
        )

    max_abs = max(abs_shifts)
    lines.append(f"max_abs_diff_tested {max_abs:.6e}")
    # Far below the tidal window width 70--580.
    if max_abs > 1.0:
        raise RuntimeError(f"Lambda resolution shift {max_abs} exceeds 1")
    text = "\n".join(lines) + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
