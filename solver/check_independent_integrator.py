"""Compare solver.tov.integrate_star with the independent RK4 stepper.

Does not modify the production solver, the catalog scores, or existing
validation files. From the repository root:

    python3 -m solver.check_independent_integrator

Writes results/independent_integrator/comparison.json,
comparison_table.csv, comparison_table.txt, and low_mass_followup.json.
"""

import csv
import json
import platform
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from solver.check_step4 import _ConstantDensity
from solver.compose_io import read_compose
from solver.constants import M_SUN_KM, mev_to_km2
from solver.eos import make_eos
from solver.independent_rk4 import (
    METHOD,
    integrate_star_rk4,
    prepare_integration,
    surface_observables,
)
from solver.sequence import stable_branch, star_at_mass
from solver.tov import integrate_star

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "independent_integrator"
MODELS = {
    "SLy4": ROOT / "data" / "compose" / "SLY4",
    "APR": ROOT / "data" / "compose" / "APR",
}
CATALOG = {"rtol": 1e-8, "atol": 1e-10, "max_step": 0.25}
SETTINGS = [
    ("loose", {"rtol": 1e-6, "atol": 1e-8, "max_step": 0.50}),
    ("catalog", dict(CATALOG)),
    ("tight", {"rtol": 1e-10, "atol": 1e-12, "max_step": 0.10}),
    ("tighter", {"rtol": 1e-12, "atol": 1e-14, "max_step": 0.05}),
]
TARGET_MASSES = (1.0, 1.4, 2.07)


def _finite(value):
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(value):
        return None
    return value


def sanitize(value):
    if isinstance(value, dict):
        return {str(key): sanitize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [sanitize(item) for item in value]
    if isinstance(value, np.ndarray):
        return sanitize(value.tolist())
    if isinstance(value, (np.floating, float)):
        return _finite(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    return value


def rel_diff(independent, production):
    independent = _finite(independent)
    production = _finite(production)
    if independent is None or production is None:
        return None
    if production == 0.0:
        return None if independent != 0.0 else 0.0
    return (independent - production) / production


def abs_diff(independent, production):
    independent = _finite(independent)
    production = _finite(production)
    if independent is None or production is None:
        return None
    return independent - production


def row(model, case, quantity, pressure, production, independent):
    return {
        "model": model,
        "case": case,
        "quantity": quantity,
        "central_pressure_MeV_fm-3": _finite(pressure),
        "production": _finite(production),
        "independent": _finite(independent),
        "abs_diff_ind_minus_prod": abs_diff(independent, production),
        "rel_diff_ind_minus_prod": rel_diff(independent, production),
    }


def from_production(star):
    mass_km = float(star.mass_msun) * M_SUN_KM
    compactness = mass_km / float(star.radius_km)
    lam = float(star.lambda_dimless)
    k2 = None
    if np.isfinite(lam) and compactness > 0.0:
        k2 = 1.5 * lam * compactness**5
    return {
        "ok": True,
        "mass_msun": float(star.mass_msun),
        "mass_km": mass_km,
        "radius_km": float(star.radius_km),
        "lambda_dimless": lam,
        "n_c": _finite(star.n_c),
        "p_c_mev": float(star.p_c_mev),
        "compactness": compactness,
        "k2_from_lambda": k2,
    }


def production_star(eos, pressure, setting):
    star = integrate_star(eos, float(pressure), **setting)
    if star is None:
        return {"ok": False, "message": "production integrator returned None", "p_c_mev": float(pressure)}
    return from_production(star)


def rk4_star(eos, pressure, setting, form="log_pressure", record_profile=False):
    return integrate_star_rk4(
        eos,
        float(pressure),
        form=form,
        record_profile=record_profile,
        **setting,
    )


def probe_star(eos, pressure, setting, dense=False):
    """DOP853 on the transcribed right-hand side, with the production controls."""
    prep = prepare_integration(
        eos,
        float(pressure),
        form="log_pressure",
        clip=True,
        invalid_metric="zeros",
    )
    if prep is None:
        return {"ok": False, "message": "central pressure is outside the table"}
    log_stop = prep["log_stop"]

    def event(radius, state):
        return float(state[1]) - log_stop

    event.terminal = True
    event.direction = -1.0
    solution = solve_ivp(
        prep["rhs"],
        (prep["radius0"], 80.0),
        np.array(prep["y0"], dtype=float),
        method="DOP853",
        rtol=setting["rtol"],
        atol=setting["atol"],
        events=event,
        max_step=setting["max_step"],
        dense_output=dense,
    )
    if solution.t_events[0].size == 0:
        return {"ok": False, "message": f"probe did not reach the surface ({solution.message})"}
    radius = float(solution.t_events[0][0])
    mass, _, y_raw = (float(value) for value in solution.y_events[0][0])
    observed = surface_observables(eos, float(pressure), radius, mass, y_raw, prep["p_stop"])
    if observed is None:
        return {"ok": False, "message": "probe surface is not usable"}
    observed["ok"] = True
    observed["message"] = None
    observed["solution"] = solution if dense else None
    observed["event_radius_km"] = radius
    observed["grid_end_km"] = float(solution.t[-1])
    return observed


def _public(result):
    if result is None:
        return None
    skip = {"profile", "solution"}
    return {key: value for key, value in result.items() if key not in skip}


def chan_k2(compactness):
    """Chan, Chan, and Leung, Phys. Rev. D 91, 044017 (2015), eq. (37), through C^6.

    Same truncation as solver.check_step4.check_constant_density.
    """
    c = compactness
    return (1.0 - 2.0 * c) ** 2 * (
        0.75
        - (9.0 / 7.0) * c
        + (121.0 / 294.0) * c**2
        - (479.0 / 11319.0) * c**3
        - (196375.0 / 1030029.0) * c**4
        - (10670812.0 / 21630609.0) * c**5
        - (32621700682.0 / 28314467181.0) * c**6
    )


def constant_density():
    """Same incompressible star as solver.check_step4.check_constant_density."""
    radius_km = 12.0
    compactness = 0.15
    mass_km = compactness * radius_km
    eps_km2 = 3.0 * mass_km / (4.0 * np.pi * radius_km**3)
    root = np.sqrt(1.0 - 2.0 * compactness)
    p_c_km2 = eps_km2 * (1.0 - root) / (3.0 * root - 1.0)
    eps_mev = eps_km2 / mev_to_km2(1.0)
    p_c_mev = p_c_km2 / mev_to_km2(1.0)
    eos = _ConstantDensity(eps_mev, p_c_mev * 1e-10)
    analytic_mass = mass_km / M_SUN_KM
    series = chan_k2(compactness)
    out = {
        "radius_km_analytic": radius_km,
        "compactness_analytic": compactness,
        "mass_msun_analytic": analytic_mass,
        "central_pressure_MeV_fm-3": p_c_mev,
        "surface_pressure_over_central": 1e-10,
        "k2_series": series,
        "note": (
            "P(R)=0 defines the analytic radius. Both integrators stop at "
            "P_surface = 1e-10 P_c, the same cutoff as solver.check_step4."
        ),
        "settings": [],
    }
    for label, setting in SETTINGS:
        prod = production_star(eos, p_c_mev, setting)
        ind = rk4_star(eos, p_c_mev, setting, record_profile=(label == "catalog"))
        probe = probe_star(eos, p_c_mev, setting, dense=False)
        entry = {
            "setting": label,
            "controls": setting,
            "production": prod,
            "independent": _public(ind),
            "probe_minus_production": _pair(probe, prod) if probe.get("ok") and prod.get("ok") else None,
            "independent_minus_production": _pair(ind, prod) if ind.get("ok") and prod.get("ok") else None,
        }
        if prod.get("ok"):
            entry["production_vs_analytic"] = {
                "mass_rel": rel_diff(prod["mass_msun"], analytic_mass),
                "radius_rel": rel_diff(prod["radius_km"], radius_km),
                "k2_rel_vs_series": rel_diff(prod["k2_from_lambda"], series),
            }
        if ind.get("ok"):
            entry["independent_vs_analytic"] = {
                "mass_rel": rel_diff(ind["mass_msun"], analytic_mass),
                "radius_rel": rel_diff(ind["radius_km"], radius_km),
                "k2_rel_vs_series": rel_diff(ind["k2"], series),
            }
        if label == "catalog" and ind.get("ok") and ind.get("profile"):
            entry["independent_interior_vs_analytic"] = _analytic_interior(
                ind["profile"], mass_km, radius_km, eps_km2
            )
        out["settings"].append(entry)
        print(
            f"  constant-density {label}: "
            f"dM {entry['independent_minus_production']['mass_msun']['abs'] if entry['independent_minus_production'] else 'failed'} "
            f"dR {entry['independent_minus_production']['radius_km']['abs'] if entry['independent_minus_production'] else 'failed'} "
            f"dLambda {entry['independent_minus_production']['lambda_dimless']['abs'] if entry['independent_minus_production'] else 'failed'}",
            flush=True,
        )
    return out


def _analytic_interior(profile, mass_km, radius_km, eps_km2):
    radius = np.asarray(profile["r_km"], dtype=float)
    mass = np.asarray(profile["m_km"], dtype=float)
    pressure = np.asarray(profile["p_km2"], dtype=float)
    # The last point is the extrapolated P=P_surface sample, not an interior node.
    keep = radius < radius_km - 1e-4
    radius = radius[keep]
    mass = mass[keep]
    pressure = pressure[keep]
    mass_ref = 4.0 * np.pi / 3.0 * eps_km2 * radius**3
    root_r = np.sqrt(np.maximum(1.0 - 2.0 * mass_km * radius**2 / radius_km**3, 0.0))
    root_s = np.sqrt(1.0 - 2.0 * mass_km / radius_km)
    pressure_ref = eps_km2 * (root_r - root_s) / (3.0 * root_s - root_r)
    # Compare only where the analytic pressure is still well above the cutoff.
    mask = pressure_ref > pressure_ref[0] * 1e-6
    dmass = np.abs(mass[mask] - mass_ref[mask]) / mass_ref[mask]
    dpressure = np.abs(pressure[mask] - pressure_ref[mask]) / pressure_ref[mask]
    worst_p = int(np.argmax(dpressure))
    return {
        "n_points": int(np.sum(mask)),
        "max_rel_mass": float(np.max(np.abs(mass - mass_ref) / mass_ref)),
        "max_rel_pressure": float(np.max(dpressure)),
        "radius_of_max_rel_pressure_km": float(radius[mask][worst_p]),
    }


def _metric(independent, production, name):
    return {
        "production": _finite(production),
        "independent": _finite(independent),
        "abs": abs_diff(independent, production),
        "rel": rel_diff(independent, production),
    }


def _pair(independent, production):
    names = (
        "mass_msun",
        "radius_km",
        "lambda_dimless",
        "y_surface",
        "y_raw",
        "k2",
        "compactness",
    )
    # Production stars derived from integrate_star have k2_from_lambda, not k2.
    out = {}
    for name in names:
        prod_value = production.get(name)
        if prod_value is None and name == "k2":
            prod_value = production.get("k2_from_lambda")
        if name not in independent and prod_value is None:
            continue
        out[name] = _metric(independent.get(name), prod_value, name)
    return out


def _interior(independent, probe):
    if not independent.get("ok") or not probe.get("ok") or probe.get("solution") is None:
        return None
    profile = independent.get("profile")
    if not profile:
        return None
    try:
        return _interior_samples(independent, probe)
    except Exception as exc:
        return {"ok": False, "message": f"{type(exc).__name__}: {exc}"}


def _interior_samples(independent, probe):
    profile = independent["profile"]
    radius = np.asarray(profile["r_km"], dtype=float)
    mass = np.asarray(profile["m_km"], dtype=float)
    pressure = np.asarray(profile["p_km2"], dtype=float)
    y_value = np.asarray(profile["y"], dtype=float)
    solution = probe["solution"]
    limit = min(float(probe["event_radius_km"]), float(radius[-1]))
    # Drop the extrapolated surface point and anything outside the DOP853 interval.
    keep = (
        (radius > float(solution.t[0]))
        & (radius <= float(solution.t[-1]))
        & (radius < limit - 1e-8)
    )
    radius = radius[keep]
    mass = mass[keep]
    pressure = pressure[keep]
    y_value = y_value[keep]
    if len(radius) < 8:
        return {"ok": False, "message": "too few shared interior radii"}
    step = max(len(radius) // 400, 1)
    index = np.arange(0, len(radius), step)
    state = solution.sol(radius[index])
    mass_d = state[0]
    pressure_d = np.exp(state[1])
    y_d = state[2]
    dmass = np.abs(mass[index] - mass_d) / np.maximum(np.abs(mass_d), 1e-30)
    dpressure = np.abs(pressure[index] - pressure_d) / np.maximum(np.abs(pressure_d), 1e-30)
    dy = np.abs(y_value[index] - y_d)
    samples = []
    pick = np.linspace(0, len(index) - 1, 12).astype(int)
    for item in pick:
        samples.append(
            {
                "r_km": float(radius[index][item]),
                "m_km_prod": float(mass_d[item]),
                "m_km_ind": float(mass[index][item]),
                "p_km2_prod": float(pressure_d[item]),
                "p_km2_ind": float(pressure[index][item]),
                "y_prod": float(y_d[item]),
                "y_ind": float(y_value[index][item]),
            }
        )
    fractions = {}
    p_c = float(pressure[0]) if pressure[0] > 0 else None
    # Central pressure on the profile is the series value at r=1e-3, not P_c.
    # Use the maximum pressure on the shared grid as the reference for fractions.
    p_ref = float(np.max(pressure))
    for fraction in (0.5, 0.1, 0.01, 1e-3, 1e-6):
        target = np.log(p_ref * fraction)
        fractions[str(fraction)] = {
            "independent": _at_log_pressure(radius, pressure, mass, y_value, target),
            "production_probe": _at_log_pressure(
                solution.t,
                np.exp(solution.y[1]),
                solution.y[0],
                solution.y[2],
                target,
            ),
        }
    return {
        "ok": True,
        "n_compared": int(len(index)),
        "max_rel_mass": float(np.max(dmass)),
        "r_km_max_rel_mass": float(radius[index][int(np.argmax(dmass))]),
        "max_rel_pressure": float(np.max(dpressure)),
        "r_km_max_rel_pressure": float(radius[index][int(np.argmax(dpressure))]),
        "max_abs_y": float(np.max(dy)),
        "r_km_max_abs_y": float(radius[index][int(np.argmax(dy))]),
        "samples": samples,
        "pressure_fractions_of_profile_max": fractions,
        "profile_max_pressure_km2": p_ref,
        "unused_central_pressure_km2": p_c,
    }


def _at_log_pressure(radius, pressure, mass, y_value, target):
    radius = np.asarray(radius, dtype=float)
    log_p = np.log(np.asarray(pressure, dtype=float))
    mass = np.asarray(mass, dtype=float)
    y_value = np.asarray(y_value, dtype=float)
    order = np.argsort(log_p)
    log_p = log_p[order]
    if target < log_p[0] or target > log_p[-1]:
        return None
    return {
        "r_km": float(np.interp(target, log_p, radius[order])),
        "m_km": float(np.interp(target, log_p, mass[order])),
        "y": float(np.interp(target, log_p, y_value[order])),
    }


def _sequence_summary(points):
    def extremes(key):
        chosen = [point for point in points if point.get(key) is not None]
        if not chosen:
            return None
        index = int(np.argmax([abs(point[key]) for point in chosen]))
        return {"value": chosen[index][key], "p_c_mev": chosen[index]["p_c_mev"]}

    finite_r = [p for p in points if p.get("dR") is not None]
    return {
        "n": len(points),
        "max_abs_dM": extremes("dM"),
        "max_abs_dR": extremes("dR"),
        "max_abs_dLambda": extremes("dLambda"),
        "rms_dR": _rms([p["dR"] for p in finite_r]),
        "rms_dM": _rms([p["dM"] for p in finite_r]),
        "rms_dLambda": _rms([p["dLambda"] for p in points if p.get("dLambda") is not None]),
    }


def _rms(values):
    values = [value for value in values if value is not None]
    if not values:
        return None
    return float(np.sqrt(np.mean(np.square(values))))


def load_eos(directory):
    n_values, pressure, energy, _neutron_mass = read_compose(directory)
    eos = make_eos(n_values, pressure, energy)
    return eos, {
        "rows_in": int(len(n_values)),
        "rows_kept": int(len(eos.n)),
        "crust_attached": bool(eos.crust_attached),
        "nonmonotonic": bool(eos.nonmonotonic),
        "acausal": bool(eos.acausal),
        "p_surface_MeV_fm-3": float(eos.p_surface),
        "p_max_MeV_fm-3": float(eos.p_max),
    }


def run_model(name, eos, info):
    print(f"{name}: production sequence count=48", flush=True)
    branch = stable_branch(eos, count=48, integrate_kwargs=CATALOG)
    targets = {}
    for mass in TARGET_MASSES:
        star = star_at_mass(eos, branch, mass, integrate_kwargs=CATALOG)
        targets[str(mass)] = None if star is None else from_production(star)
        print(f"  target {mass}: {'missing' if star is None else star.p_c_mev}", flush=True)
    peak = from_production(branch[-1])
    headline = {
        "M_TOV": peak,
        "mass_1.0": targets["1.0"],
        "mass_1.4": targets["1.4"],
        "mass_2.07": targets["2.07"],
    }
    convergence = {}
    interiors = {}
    for key, star in headline.items():
        if star is None:
            convergence[key] = None
            continue
        print(f"  {name} {key} convergence", flush=True)
        convergence[key] = []
        for label, setting in SETTINGS:
            want_profile = label in ("catalog", "tighter")
            prod = production_star(eos, star["p_c_mev"], setting)
            ind = rk4_star(eos, star["p_c_mev"], setting, record_profile=want_profile)
            probe = probe_star(eos, star["p_c_mev"], setting, dense=want_profile)
            compared = dict(prod)
            # y and k2 are not returned by integrate_star. The probe is DOP853
            # on the transcribed RHS; y is comparable only when that probe
            # reproduces integrate_star.
            if probe.get("ok"):
                for field in ("y_raw", "y_surface", "k2"):
                    compared[field] = probe.get(field)
            entry = {
                "setting": label,
                "controls": setting,
                "production": prod,
                "y_k2_source": "DOP853 probe on the transcribed right-hand side",
                "independent": _public(ind),
                "probe_minus_production": _pair(probe, prod) if probe.get("ok") and prod.get("ok") else {"ok": False, "probe": _public(probe)},
                "independent_minus_production": _pair(ind, compared) if ind.get("ok") and prod.get("ok") else None,
            }
            if want_profile:
                entry["interior"] = _interior(ind, probe)
                interiors[f"{key}_{label}"] = entry["interior"]
            d_lambda = None
            if entry["independent_minus_production"]:
                d_lambda = entry["independent_minus_production"]["lambda_dimless"]["abs"]
            print(f"    {label} dLambda {d_lambda} steps {ind.get('n_accepted')} {ind.get('elapsed_s', 0):.2f}s", flush=True)
            convergence[key].append(entry)

    print(f"  {name} matched sequence", flush=True)
    sequence = []
    seen = set()
    paired = [(float(star.p_c_mev), from_production(star)) for star in branch]
    for star in targets.values():
        if star is not None:
            paired.append((float(star["p_c_mev"]), star))
    for pressure, prod in paired:
        key = round(pressure, 12)
        if key in seen:
            continue
        seen.add(key)
        ind = rk4_star(eos, pressure, CATALOG, record_profile=False)
        if not prod.get("ok") or not ind.get("ok"):
            sequence.append(
                {
                    "p_c_mev": pressure,
                    "ok": False,
                    "production_ok": bool(prod.get("ok")),
                    "independent_ok": bool(ind.get("ok")),
                    "independent_message": ind.get("message"),
                }
            )
            continue
        sequence.append(
            {
                "p_c_mev": pressure,
                "ok": True,
                "M_prod": prod["mass_msun"],
                "R_prod": prod["radius_km"],
                "Lambda_prod": prod["lambda_dimless"],
                "M_ind": ind["mass_msun"],
                "R_ind": ind["radius_km"],
                "Lambda_ind": ind["lambda_dimless"],
                "y_surface_ind": ind.get("y_surface"),
                "dM": abs_diff(ind["mass_msun"], prod["mass_msun"]),
                "dR": abs_diff(ind["radius_km"], prod["radius_km"]),
                "dLambda": abs_diff(ind["lambda_dimless"], prod["lambda_dimless"]),
                "rel_dM": rel_diff(ind["mass_msun"], prod["mass_msun"]),
                "rel_dR": rel_diff(ind["radius_km"], prod["radius_km"]),
                "rel_dLambda": rel_diff(ind["lambda_dimless"], prod["lambda_dimless"]),
                "surface_extrapolation_km": ind.get("surface_extrapolation_km"),
            }
        )
    print(f"  {name} central-pressure sampling", flush=True)
    sampling = {"48": _sampling_record(branch, targets)}
    for count in (24, 96):
        sampled = stable_branch(eos, count=count, integrate_kwargs=CATALOG)
        sampled_targets = {}
        for mass in TARGET_MASSES:
            star = star_at_mass(eos, sampled, mass, integrate_kwargs=CATALOG)
            sampled_targets[str(mass)] = None if star is None else from_production(star)
        sampling[str(count)] = _sampling_record(sampled, sampled_targets)
        # Integrator difference at the sampled 1.4 pressure, catalog RK4.
        star14 = sampled_targets["1.4"]
        if star14 is not None:
            ind = rk4_star(eos, star14["p_c_mev"], CATALOG)
            sampling[str(count)]["rk4_at_1.4"] = _pair(ind, star14) if ind.get("ok") else _public(ind)

    print(f"  {name} max_step and linear-pressure checks", flush=True)
    star14 = targets["1.4"]
    extras = []
    if star14 is not None:
        for max_step in (1.0, 0.05):
            setting = {"rtol": CATALOG["rtol"], "atol": CATALOG["atol"], "max_step": max_step}
            prod = production_star(eos, star14["p_c_mev"], setting)
            ind = rk4_star(eos, star14["p_c_mev"], setting)
            extras.append(
                {
                    "kind": "max_step",
                    "controls": setting,
                    "independent_minus_production": _pair(ind, prod) if ind.get("ok") and prod.get("ok") else None,
                    "independent_ok": bool(ind.get("ok")),
                    "message": ind.get("message"),
                    "n_accepted": ind.get("n_accepted"),
                    "surface_extrapolation_km": ind.get("surface_extrapolation_km"),
                }
            )
        linear = rk4_star(eos, star14["p_c_mev"], CATALOG, form="linear_pressure")
        prod = production_star(eos, star14["p_c_mev"], CATALOG)
        extras.append(
            {
                "kind": "linear_pressure",
                "controls": dict(CATALOG),
                "independent_minus_production": _pair(linear, prod) if linear.get("ok") and prod.get("ok") else None,
                "independent_ok": bool(linear.get("ok")),
                "message": linear.get("message"),
                "n_accepted": linear.get("n_accepted"),
                "elapsed_s": linear.get("elapsed_s"),
                "surface_extrapolation_km": linear.get("surface_extrapolation_km"),
                "note": (
                    "State is (m, P, y) rather than (m, ln P, y). "
                    "The pressure error scale is atol*P_surface + rtol*|P|."
                ),
            }
        )
    return {
        "eos": info,
        "n_branch": len(branch),
        "headline_production_catalog": headline,
        "convergence": convergence,
        "sequence_summary": _sequence_summary([p for p in sequence if p.get("ok")]),
        "sequence": sequence,
        "sampling": sampling,
        "formulation_and_max_step": extras,
        "extreme_point_refinement": refine_extremes(eos, sequence),
    }


def refine_extremes(eos, sequence):
    """Reintegrate the matched points with the largest catalog-tolerance differences.

    Large absolute Lambda differences on the sequence sit at low mass, where Lambda
    itself is huge. This rerun asks whether those differences fall as the tolerance
    is tightened. The central pressures are not changed.
    """
    usable = [point for point in sequence if point.get("ok") and point.get("dLambda") is not None and point.get("dR") is not None]
    if not usable:
        return []
    chosen = []
    seen = set()
    for key in ("dLambda", "dR"):
        point = max(usable, key=lambda item: abs(item[key]))
        if point["p_c_mev"] in seen:
            continue
        seen.add(point["p_c_mev"])
        chosen.append(point)
    refined = []
    for point in chosen:
        pressure = float(point["p_c_mev"])
        print(f"    refine Pc {pressure:.6e}", flush=True)
        settings = []
        for label, setting in SETTINGS:
            if label == "loose":
                continue
            prod = production_star(eos, pressure, setting)
            ind = rk4_star(eos, pressure, setting)
            if not prod.get("ok") or not ind.get("ok"):
                settings.append({"setting": label, "ok": False, "message": ind.get("message")})
                continue
            settings.append(
                {
                    "setting": label,
                    "controls": setting,
                    "mass_msun_production": prod["mass_msun"],
                    "radius_km_production": prod["radius_km"],
                    "lambda_production": prod["lambda_dimless"],
                    "mass_msun_independent": ind["mass_msun"],
                    "radius_km_independent": ind["radius_km"],
                    "lambda_independent": ind["lambda_dimless"],
                    "abs_diff_mass": abs_diff(ind["mass_msun"], prod["mass_msun"]),
                    "abs_diff_radius_km": abs_diff(ind["radius_km"], prod["radius_km"]),
                    "abs_diff_lambda": abs_diff(ind["lambda_dimless"], prod["lambda_dimless"]),
                    "rel_diff_radius": rel_diff(ind["radius_km"], prod["radius_km"]),
                    "rel_diff_lambda": rel_diff(ind["lambda_dimless"], prod["lambda_dimless"]),
                    "n_accepted": ind.get("n_accepted"),
                    "surface_extrapolation_km": ind.get("surface_extrapolation_km"),
                }
            )
        refined.append(
            {
                "p_c_mev": pressure,
                "catalog_sequence_mass_msun": point["M_prod"],
                "catalog_sequence_abs_dR": point["dR"],
                "catalog_sequence_abs_dLambda": point["dLambda"],
                "catalog_sequence_rel_dLambda": point["rel_dLambda"],
                "why": "largest |dLambda| or largest |dR| on the catalog matched sequence",
                "settings": settings,
            }
        )
    return refined


def _sampling_record(branch, targets):
    peak = branch[-1]
    if hasattr(peak, "mass_msun"):
        maximum = from_production(peak)
    else:
        maximum = peak
    return {
        "M_TOV": maximum["mass_msun"],
        "R_at_M_TOV": maximum["radius_km"],
        "Lambda_at_M_TOV": maximum["lambda_dimless"],
        "p_c_M_TOV": maximum["p_c_mev"],
        "mass_1.4": None
        if targets["1.4"] is None
        else {
            "mass_msun": targets["1.4"]["mass_msun"],
            "radius_km": targets["1.4"]["radius_km"],
            "lambda_dimless": targets["1.4"]["lambda_dimless"],
            "p_c_mev": targets["1.4"]["p_c_mev"],
            "n_c": targets["1.4"]["n_c"],
        },
    }


def frozen_reference():
    """Read the existing validation files. They are not rewritten."""
    step5 = (ROOT / "results" / "step5_sly_apr.txt").read_text(encoding="utf-8")
    lam = (ROOT / "results" / "lambda_convergence.txt").read_text(encoding="utf-8")
    parsed = {"step5": {}, "lambda_default": {}}
    for line in step5.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] in MODELS and parts[1] in ("M_TOV", "R_1.4", "Lambda_1.4"):
            parsed["step5"].setdefault(parts[0], {})[parts[1]] = parts[2]
    for line in lam.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[0] in MODELS and parts[1] == "ode" and parts[2] == "default":
            parsed["lambda_default"][parts[0]] = {"Lambda_1.4": parts[3], "R_1.4": parts[4]}
    return parsed


def _setting_entry(model, case_prefix, quantity, pressure, entry, side="independent_minus_production"):
    pair = entry.get(side) or {}
    metric = pair.get(quantity) or {}
    return row(
        model,
        case_prefix,
        quantity,
        pressure,
        metric.get("production"),
        metric.get("independent"),
    )


def build_rows(payload):
    rows = []
    for entry in payload["constant_density"]["settings"]:
        if not entry.get("independent_minus_production"):
            continue
        pressure = payload["constant_density"]["central_pressure_MeV_fm-3"]
        for quantity in ("mass_msun", "radius_km", "lambda_dimless"):
            rows.append(
                _setting_entry(
                    "constant_density",
                    entry["setting"],
                    quantity,
                    pressure,
                    entry,
                )
            )
    for name, model in payload["models"].items():
        for key, entries in model["convergence"].items():
            if not entries:
                continue
            pressure = model["headline_production_catalog"][key]["p_c_mev"]
            for entry in entries:
                for quantity in ("mass_msun", "radius_km", "lambda_dimless", "y_surface", "k2", "compactness"):
                    if entry.get("independent_minus_production") and quantity in entry["independent_minus_production"]:
                        rows.append(
                            _setting_entry(
                                name,
                                f"{entry['setting']}_{key}",
                                quantity,
                                pressure,
                                entry,
                            )
                        )
        summary = model["sequence_summary"]
        for quantity, field in (
            ("mass_msun", "max_abs_dM"),
            ("radius_km", "max_abs_dR"),
            ("lambda_dimless", "max_abs_dLambda"),
        ):
            extreme = summary.get(field) or {}
            rows.append(
                {
                    "model": name,
                    "case": "sequence_max_abs_catalog",
                    "quantity": quantity,
                    "central_pressure_MeV_fm-3": extreme.get("p_c_mev"),
                    "production": None,
                    "independent": None,
                    "abs_diff_ind_minus_prod": extreme.get("value"),
                    "rel_diff_ind_minus_prod": None,
                }
            )
    return rows


def write_table(rows, path_csv, path_txt):
    fields = [
        "model",
        "case",
        "quantity",
        "central_pressure_MeV_fm-3",
        "production",
        "independent",
        "abs_diff_ind_minus_prod",
        "rel_diff_ind_minus_prod",
    ]
    with path_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for item in rows:
            writer.writerow({key: "" if item.get(key) is None else item.get(key) for key in fields})
    lines = [
        "Independent RK4 minus production DOP853.",
        "catalog = rtol 1e-8, atol 1e-10, max_step 0.25 km.",
        "tighter = rtol 1e-12, atol 1e-14, max_step 0.05 km.",
        "Pressures are matched. Differences are independent minus production.",
        "",
    ]
    show = [
        item
        for item in rows
        if item["quantity"] in ("mass_msun", "radius_km", "lambda_dimless")
        and (
            item["case"] in ("catalog", "tighter", "catalog_mass_1.4", "tighter_mass_1.4", "catalog_M_TOV", "tighter_M_TOV", "catalog_mass_1.0", "catalog_mass_2.07", "tighter_mass_1.0", "tighter_mass_2.07")
            or item["case"] == "sequence_max_abs_catalog"
            or item["model"] == "constant_density" and item["case"] in ("catalog", "tighter")
        )
    ]
    header = f"{'model':<18} {'case':<22} {'quantity':<16} {'production':>16} {'independent':>16} {'abs diff':>14} {'rel diff':>14}"
    lines.append(header)
    for item in show:
        lines.append(
            f"{item['model']:<18} {item['case']:<22} {item['quantity']:<16} "
            f"{_cell(item['production']):>16} {_cell(item['independent']):>16} "
            f"{_cell(item['abs_diff_ind_minus_prod'], '.6e'):>14} "
            f"{_cell(item['rel_diff_ind_minus_prod'], '.6e'):>14}"
        )
    lines.append("")
    lines.append(
        "sequence_max_abs_catalog is the signed difference at the one matched central "
        "pressure where that absolute difference is largest. For Lambda this is a star "
        "near 0.1 solar masses, where Lambda is 10^8 to 10^9. The relative difference, "
        "and the same point at tighter tolerances, is in low_mass_followup.json."
    )
    path_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _cell(value, spec=".8g"):
    if value is None:
        return "—"
    return format(value, spec)


def compare_frozen(payload, frozen):
    notes = []
    for name, model in payload["models"].items():
        star = model["headline_production_catalog"]["mass_1.4"]
        maximum = model["headline_production_catalog"]["M_TOV"]
        if star is None:
            notes.append(f"{name} has no 1.4 solar-mass star in this run")
            continue
        frozen_lam = frozen["lambda_default"].get(name, {})
        if frozen_lam:
            d_lam = float(star["lambda_dimless"]) - float(frozen_lam["Lambda_1.4"])
            d_r = float(star["radius_km"]) - float(frozen_lam["R_1.4"])
            notes.append(
                {
                    "model": name,
                    "quantity": "Lambda_1.4 and R_1.4",
                    "this_run_production": {
                        "Lambda_1.4": star["lambda_dimless"],
                        "R_1.4": star["radius_km"],
                    },
                    "frozen_lambda_convergence_default": frozen_lam,
                    "abs_diff_this_minus_frozen": {"Lambda_1.4": d_lam, "R_1.4": d_r},
                }
            )
        step5 = frozen["step5"].get(name, {})
        if step5.get("M_TOV"):
            notes.append(
                {
                    "model": name,
                    "quantity": "M_TOV",
                    "this_run_production": maximum["mass_msun"],
                    "frozen_step5_solver_column": float(step5["M_TOV"]),
                    "abs_diff_this_minus_frozen": maximum["mass_msun"] - float(step5["M_TOV"]),
                }
            )
    return notes


def main():
    print("constant-density analytic star", flush=True)
    density = constant_density()
    models = {}
    for name, directory in MODELS.items():
        if not directory.exists():
            raise SystemExit(f"missing CompOSE directory {directory}")
        eos, info = load_eos(directory)
        if info["crust_attached"]:
            raise SystemExit(f"{name} received a crust splice; the validation tables are not supposed to")
        models[name] = run_model(name, eos, info)
    payload = {
        "command": "python3 -m solver.check_independent_integrator",
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scipy": __import__("scipy").__version__,
        "production_method": "scipy.integrate.solve_ivp method DOP853, state (m, ln P, y), event at the table surface",
        "independent_method": METHOD + ", state (m, ln P, y) for the primary comparison",
        "difference_sign": "independent minus production",
        "independence": {
            "independent": [
                "The stepper is hand-written classical RK4. It does not call scipy.integrate or solver.tov.integrate_star.",
                "The local error is the Richardson difference of one step and two half steps, divided by 15. DOP853 uses its embedded 8th-order pair.",
                "The RK4 surface is the last interior point plus a linear shell thinner than 1e-9 km. DOP853 stops on a root of ln P - ln P_surface.",
                "RK4 does not evaluate the right-hand side below the surface. DOP853 can step across it; the production right-hand side then replaces that pressure by P_surface.",
            ],
            "shared": [
                "CompOSE SLy4 and APR tables, read by solver.compose_io.read_compose and built by solver.eos.make_eos.",
                "Log-log interpolation of energy density, baryon density, and the segment sound speed.",
                "Unit conversions in solver.constants.",
                "The TOV and l=2 equations, the r=1e-3 km series, y=2, the surface subtraction 4*pi*R^3*eps/M, and the algebraic map from y to Lambda. These are transcribed in solver.independent_rk4 and checked by a DOP853 probe against solver.tov.integrate_star.",
                "The primary dependent variables are (m, ln P, y) in both integrators.",
            ],
            "not_a_physical_validation": (
                "Agreement tests the numerical integrator on a shared equation, equation of state, "
                "and boundary treatment. It does not independently re-derive the stellar model."
            ),
        },
        "constant_density": density,
        "models": models,
        "frozen_file_comparison": None,
        "n_c_note": (
            "At a matched central pressure, n_c is eos.n_of_p(P_c) in both calculations, "
            "so it is not an integrator output."
        ),
    }
    payload["frozen_file_comparison"] = compare_frozen(payload, frozen_reference())
    rows = build_rows(payload)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comparison.json").write_text(
        json.dumps(sanitize(payload), indent=2) + "\n",
        encoding="utf-8",
    )
    follow = {
        name: model.get("extreme_point_refinement")
        for name, model in models.items()
    }
    (OUT / "low_mass_followup.json").write_text(
        json.dumps(sanitize(follow), indent=2) + "\n",
        encoding="utf-8",
    )
    write_table(rows, OUT / "comparison_table.csv", OUT / "comparison_table.txt")
    print(f"wrote {OUT}", flush=True)


if __name__ == "__main__":
    main()
