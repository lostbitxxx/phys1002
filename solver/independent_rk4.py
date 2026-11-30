"""Independent RK4 integrator for one nonrotating star.

The stepper is classical fourth-order Runge--Kutta. The local error is the
Richardson difference between one step of size h and two steps of size h/2.
This module does not call scipy.integrate and does not call solver.tov.

The TOV equation, the l=2 tidal equation, the central series, the surface
correction to y, and the Love-number algebra are the same relations as in
solver.tov.integrate_star. They are written out again here so that a match
against that function tests the transcription, and a match of this stepper
against DOP853 on this transcription tests the integrator.

Primary dependent variables are (m, ln P, y), as in the production solver.
form="linear_pressure" integrates P instead of ln P and is only a
formulation check.
"""

import time

import numpy as np

from solver.constants import km2_to_mev, mass_km_to_msun, mev_to_km2

METHOD = "classical RK4, Richardson step doubling"

# Stop once the unresolved shell above the table surface is thinner than this.
_SHELL_KM = 1e-9


def love_number(compactness, y_radius):
    """k2 from the surface value of r H'/H. Same expression as solver.tov._love_number."""
    c = compactness
    y = y_radius
    if c <= 0.0 or c >= 0.5:
        return np.nan
    factor = (1.0 - 2.0 * c) ** 2 * (2.0 - y + 2.0 * c * (y - 1.0))
    bracket = 2.0 - y + 2.0 * c * (y - 1.0)
    log_term = 3.0 * (1.0 - 2.0 * c) ** 2 * bracket * np.log(1.0 - 2.0 * c)
    polynomial = 2.0 * c * (6.0 - 3.0 * y + 3.0 * c * (5.0 * y - 8.0))
    cubic = 4.0 * c**3 * (
        13.0 - 11.0 * y + c * (3.0 * y - 2.0) + 2.0 * c**2 * (1.0 + y)
    )
    denom = polynomial + cubic + log_term
    if denom == 0.0:
        return np.nan
    return (8.0 / 5.0) * c**5 * factor / denom


def prepare_integration(eos, p_c_mev, form="log_pressure", clip=False, invalid_metric="nan"):
    """Initial data and the right-hand side for one central pressure.

    clip=True repeats the production solver's replacement of a sub-surface
    pressure by the table surface pressure. The RK4 stepper keeps clip=False
    and does not evaluate the right-hand side below the surface.
    invalid_metric="zeros" repeats the production solver's zero derivative
    when 1-2m/r is not positive. The RK4 stepper uses "nan" so that step is
    rejected. Neither branch is taken on a regular star.
    """
    if form not in ("log_pressure", "linear_pressure"):
        raise ValueError(f"unknown form {form}")
    if invalid_metric not in ("nan", "zeros"):
        raise ValueError(f"unknown invalid_metric {invalid_metric}")
    if p_c_mev <= eos.p_surface or p_c_mev > eos.p_max:
        return None
    p_c = mev_to_km2(p_c_mev)
    p_stop = mev_to_km2(eos.p_surface)
    log_stop = float(np.log(p_stop))

    def eps_of_p(p_km2):
        return mev_to_km2(float(eos.eps_of_p(km2_to_mev(p_km2))))

    def cs2_of_p(p_km2):
        return float(eos.cs2_of_p(km2_to_mev(p_km2)))

    eps_c = eps_of_p(p_c)
    radius0 = 1e-3
    mass0 = 4.0 * np.pi / 3.0 * eps_c * radius0**3
    pressure0 = p_c - (2.0 * np.pi / 3.0) * (eps_c + p_c) * (eps_c + 3.0 * p_c) * radius0**2
    if not np.isfinite(pressure0) or pressure0 <= p_stop:
        return None

    n_rhs = [0]

    def rhs(radius, state):
        n_rhs[0] += 1
        mass = float(state[0])
        y_value = float(state[2])
        if form == "log_pressure":
            pressure = float(np.exp(state[1]))
        else:
            pressure = float(state[1])
        if clip and (not np.isfinite(pressure) or pressure < p_stop):
            pressure = p_stop
        if not np.isfinite(pressure) or pressure <= 0.0:
            return np.full(3, np.nan)
        energy = eps_of_p(pressure)
        metric = 1.0 - 2.0 * mass / radius
        if metric <= 0.0:
            if invalid_metric == "zeros":
                return np.zeros(3)
            return np.full(3, np.nan)
        mass_term = mass + 4.0 * np.pi * radius**3 * pressure
        dpressure = -(energy + pressure) * mass_term / (radius * radius * metric)
        redshift = 2.0 * mass_term / (radius * radius * metric)
        sound = cs2_of_p(pressure)
        if not np.isfinite(sound) or sound <= 0.0:
            enthalpy_over_cs2 = 0.0
        else:
            enthalpy_over_cs2 = (energy + pressure) / sound
        one_minus = 1.0 / metric
        source = 4.0 * np.pi * one_minus * (
            5.0 * energy + 9.0 * pressure + enthalpy_over_cs2
        )
        source = source - 6.0 * one_minus / radius**2 - redshift**2
        dy = (
            -y_value**2
            - y_value * one_minus * (1.0 + 4.0 * np.pi * radius**2 * (pressure - energy))
            - radius**2 * source
        ) / radius
        if form == "log_pressure":
            second = dpressure / pressure
        else:
            second = dpressure
        return np.array(
            [4.0 * np.pi * radius**2 * energy, second, dy],
            dtype=float,
        )

    if form == "log_pressure":
        y0 = np.array([mass0, np.log(pressure0), 2.0], dtype=float)
    else:
        y0 = np.array([mass0, pressure0, 2.0], dtype=float)
    return {
        "radius0": radius0,
        "y0": y0,
        "log_stop": log_stop,
        "p_stop": float(p_stop),
        "p_c": float(p_c),
        "p_c_mev": float(p_c_mev),
        "eps_of_p": eps_of_p,
        "rhs": rhs,
        "n_rhs": n_rhs,
        "form": form,
        "clip": clip,
    }


def surface_observables(eos, p_c_mev, radius_km, mass_km, y_raw, p_stop):
    """Apply the surface jump in y and convert the Love number to Lambda."""
    energy_surface = mev_to_km2(float(eos.eps_of_p(km2_to_mev(p_stop))))
    if mass_km <= 0.0 or radius_km <= 2.0 * mass_km:
        return None
    y_surface = y_raw - 4.0 * np.pi * radius_km**3 * energy_surface / mass_km
    compactness = mass_km / radius_km
    k2 = love_number(compactness, y_surface)
    if not np.isfinite(k2) or k2 <= 0.0:
        tidal = np.nan
    else:
        tidal = (2.0 / 3.0) * k2 / compactness**5
    n_c = float(eos.n_of_p(p_c_mev))
    return {
        "mass_msun": float(mass_km_to_msun(mass_km)),
        "mass_km": float(mass_km),
        "radius_km": float(radius_km),
        "lambda_dimless": float(tidal),
        "n_c": n_c,
        "p_c_mev": float(p_c_mev),
        "y_raw": float(y_raw),
        "y_surface": float(y_surface),
        "k2": float(k2) if np.isfinite(k2) else None,
        "compactness": float(compactness),
        "eps_surface_km2": float(energy_surface),
    }


def _below_surface(state, form, log_stop, p_stop):
    if not np.all(np.isfinite(state)):
        return True
    if form == "log_pressure":
        return float(state[1]) <= log_stop
    return float(state[1]) <= p_stop


def _rk4_from_k1(rhs, radius, state, step, k1):
    k2 = rhs(radius + 0.5 * step, state + (0.5 * step) * k1)
    k3 = rhs(radius + 0.5 * step, state + (0.5 * step) * k2)
    k4 = rhs(radius + step, state + step * k3)
    return state + (step / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def _local_error(state_half, state_full, form, p_stop, rtol, atol):
    """Estimated error of the two-half-step result, in units of the tolerance."""
    delta = state_half - state_full
    magnitude = np.maximum(np.abs(state_half), np.abs(state_full))
    scale = atol + rtol * magnitude
    if form == "linear_pressure":
        scale = np.array(scale, dtype=float)
        pressure = max(abs(float(state_half[1])), abs(float(state_full[1])))
        scale[1] = atol * p_stop + rtol * pressure
    ratio = np.abs(delta) / np.maximum(scale, 1e-300)
    # error(two half steps) ≈ |y_half - y_full| / (2^4 - 1)
    return float(np.max(ratio) / 15.0)


def _shell_remaining(state, k1, form, log_stop):
    """Linear estimate of the radius still to go until ln P = ln P_surface."""
    if form == "log_pressure":
        dln = float(k1[1])
        gap = float(state[1]) - log_stop
    else:
        pressure = float(state[1])
        if pressure <= 0.0:
            return None
        dln = float(k1[1]) / pressure
        gap = float(np.log(pressure)) - log_stop
    if not np.isfinite(dln) or dln >= 0.0 or gap <= 0.0:
        return None
    return gap / (-dln)


def integrate_star_rk4(
    eos,
    p_c_mev,
    rtol=1e-8,
    atol=1e-10,
    max_step=0.25,
    form="log_pressure",
    record_profile=False,
    max_accepted=250000,
):
    """Integrate one star. The reported radius includes a final shell thinner than 1e-9 km.

    That shell is estimated from d ln P/dr at the last interior point and is
    stored as surface_extrapolation_km. Mass and y are not changed across it.
    """
    started = time.perf_counter()
    prep = prepare_integration(
        eos,
        p_c_mev,
        form=form,
        clip=False,
        invalid_metric="nan",
    )
    if prep is None:
        return {
            "ok": False,
            "message": "central pressure is outside the table or the series start is below the surface",
            "method": METHOD,
            "form": form,
            "p_c_mev": float(p_c_mev),
            "rtol": float(rtol),
            "atol": float(atol),
            "max_step": float(max_step),
        }

    rhs = prep["rhs"]
    log_stop = prep["log_stop"]
    p_stop = prep["p_stop"]
    radius = float(prep["radius0"])
    state = np.array(prep["y0"], dtype=float)
    step = min(float(max_step), 1e-3)
    accepted = 0
    rejected = 0
    stalls = 0
    extrapolation = 0.0
    dydr_stop = None
    profile_r = [radius]
    profile_m = [float(state[0])]
    profile_p = [float(np.exp(state[1]) if form == "log_pressure" else state[1])]
    profile_y = [float(state[2])]
    message = None

    while accepted < max_accepted and radius < 80.0:
        k1 = rhs(radius, state)
        if not np.all(np.isfinite(k1)):
            rejected += 1
            stalls += 1
            step *= 0.5
            if stalls > 40 or step < 1e-15:
                message = "right-hand side is not finite"
                break
            continue
        remain = _shell_remaining(state, k1, form, log_stop)
        if remain is not None and remain <= _SHELL_KM:
            extrapolation = float(remain)
            dydr_stop = float(k1[2])
            message = None
            break

        step_try = min(step, float(max_step), 80.0 - radius)
        if remain is not None:
            step_try = min(step_try, 0.5 * remain)
        if step_try < 1e-15:
            if remain is not None and remain < 1e-6:
                extrapolation = float(remain)
                dydr_stop = float(k1[2])
                message = None
                break
            message = "step underflow before the surface"
            break

        state_full = _rk4_from_k1(rhs, radius, state, step_try, k1)
        state_mid = _rk4_from_k1(rhs, radius, state, 0.5 * step_try, k1)
        if not np.all(np.isfinite(state_mid)):
            rejected += 1
            stalls += 1
            step = step_try * 0.5
            continue
        k_mid = rhs(radius + 0.5 * step_try, state_mid)
        if not np.all(np.isfinite(k_mid)):
            rejected += 1
            stalls += 1
            step = step_try * 0.5
            continue
        state_half = _rk4_from_k1(rhs, radius + 0.5 * step_try, state_mid, 0.5 * step_try, k_mid)
        crossed = _below_surface(state_full, form, log_stop, p_stop) or _below_surface(
            state_half, form, log_stop, p_stop
        )
        if crossed or not np.all(np.isfinite(state_half)):
            rejected += 1
            stalls += 1
            step = step_try * 0.5
            if stalls > 60:
                message = "could not cross the surface with a finite step"
                break
            continue

        error = _local_error(state_half, state_full, form, p_stop, rtol, atol)
        if not np.isfinite(error):
            rejected += 1
            stalls += 1
            step = step_try * 0.5
            continue
        if error <= 1.0:
            radius = radius + step_try
            state = state_half
            accepted += 1
            stalls = 0
            if record_profile:
                pressure = float(np.exp(state[1]) if form == "log_pressure" else state[1])
                profile_r.append(radius)
                profile_m.append(float(state[0]))
                profile_p.append(pressure)
                profile_y.append(float(state[2]))
            if error == 0.0:
                factor = 5.0
            else:
                factor = 0.9 * error ** (-0.2)
            step = min(float(max_step), step_try * float(np.clip(factor, 0.5, 5.0)))
        else:
            rejected += 1
            stalls += 1
            factor = 0.9 * error ** (-0.2)
            step = step_try * float(np.clip(factor, 0.1, 0.5))
            if stalls > 60:
                message = "local error did not fall below the tolerance"
                break
    else:
        if accepted >= max_accepted:
            message = "accepted-step limit reached before the surface"
        elif radius >= 80.0:
            message = "radius limit reached before the surface"

    elapsed = time.perf_counter() - started
    base = {
        "method": METHOD,
        "form": form,
        "p_c_mev": float(p_c_mev),
        "rtol": float(rtol),
        "atol": float(atol),
        "max_step": float(max_step),
        "n_accepted": accepted,
        "n_rejected": rejected,
        "n_rhs": int(prep["n_rhs"][0]),
        "elapsed_s": elapsed,
        "surface_extrapolation_km": extrapolation,
    }
    if message is not None:
        gap = None
        if form == "log_pressure":
            gap = float(state[1] - log_stop)
        elif state[1] > 0.0:
            gap = float(np.log(state[1]) - log_stop)
        base.update({"ok": False, "message": message, "radius_reached_km": radius, "dlnp_gap": gap})
        return base

    radius_surface = radius + extrapolation
    y_bound = None if dydr_stop is None else abs(dydr_stop) * extrapolation
    observed = surface_observables(
        eos,
        p_c_mev,
        radius_surface,
        float(state[0]),
        float(state[2]),
        p_stop,
    )
    if observed is None:
        base.update({"ok": False, "message": "surface mass or compactness is not usable"})
        return base
    if record_profile:
        profile_r.append(radius_surface)
        profile_m.append(float(state[0]))
        profile_p.append(p_stop)
        profile_y.append(float(state[2]))
        observed["profile"] = {
            "r_km": profile_r,
            "m_km": profile_m,
            "p_km2": profile_p,
            "y": profile_y,
        }
    if form == "log_pressure":
        dln_gap = float(state[1] - log_stop)
    elif state[1] > 0.0:
        dln_gap = float(np.log(state[1]) - log_stop)
    else:
        dln_gap = None
    observed.update(base)
    observed.update(
        {
            "ok": True,
            "message": None,
            "radius_before_extrapolation_km": float(radius),
            "dlnp_gap": dln_gap,
            "dydr_at_stop": dydr_stop,
            "y_extrapolation_bound": y_bound,
        }
    )
    return observed
