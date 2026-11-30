"""Stable stellar sequence and the four quantities required by the cuts."""

import numpy as np

from solver.tov import integrate_star

MASS_1_4 = 1.4
MASS_2_07 = 2.07


def _pressure_grid(eos, count):
    core = np.where(eos.n >= 1e-3)[0]
    low = eos.pressure[core[0]] if len(core) else eos.pressure[1]
    low = max(float(low), float(eos.p_surface) * 10.0)
    high = float(eos.p_max) * (1.0 - 1e-8)
    if high <= low:
        raise ValueError("the table does not have a range of central pressures")
    return np.geomspace(low, high, count)


def _refine_peak(eos, stars, peak, integrate_kwargs=None):
    """Sample central pressures between the neighbors of the heaviest star."""
    integrate_kwargs = {} if integrate_kwargs is None else integrate_kwargs
    left = stars[max(peak - 1, 0)]
    right = stars[min(peak + 1, len(stars) - 1)]
    best = stars[peak]
    if right.p_c_mev <= left.p_c_mev:
        return best
    for pressure in np.geomspace(left.p_c_mev, right.p_c_mev, 17):
        star = integrate_star(eos, float(pressure), **integrate_kwargs)
        if star is not None and np.isfinite(star.mass_msun) and star.mass_msun > best.mass_msun:
            best = star
    return best


def stable_branch(eos, count=48, integrate_kwargs=None):
    """Stars from the first sampled central pressure through the maximum mass."""
    integrate_kwargs = {} if integrate_kwargs is None else integrate_kwargs
    stars = []
    for pressure in _pressure_grid(eos, count):
        star = integrate_star(eos, pressure, **integrate_kwargs)
        if star is not None and np.isfinite(star.mass_msun):
            stars.append(star)
    if len(stars) < 4:
        raise RuntimeError("the sequence has fewer than four converged stars")
    peak = int(np.argmax([star.mass_msun for star in stars]))
    best = _refine_peak(eos, stars, peak, integrate_kwargs=integrate_kwargs)
    branch = [star for star in stars[: peak + 1] if star.p_c_mev < best.p_c_mev]
    branch.append(best)
    masses = [star.mass_msun for star in branch]
    kept = [branch[0]]
    for star in branch[1:]:
        if star.mass_msun > kept[-1].mass_msun:
            kept.append(star)
    if len(kept) < 2:
        raise RuntimeError("the stable branch is not increasing in mass")
    return kept


def star_at_mass(eos, branch, mass, tolerance=1e-4, integrate_kwargs=None):
    """Reintegrate at the central pressure whose gravitational mass is the target."""
    integrate_kwargs = {} if integrate_kwargs is None else integrate_kwargs
    masses = np.array([star.mass_msun for star in branch])
    if mass > masses[-1] or mass < masses[0]:
        return None
    index = int(np.searchsorted(masses, mass))
    low = branch[max(index - 1, 0)]
    high = branch[min(index, len(branch) - 1)]
    star = None
    for _ in range(16):
        pressure = float(np.sqrt(low.p_c_mev * high.p_c_mev))
        star = integrate_star(eos, pressure, **integrate_kwargs)
        if star is None or not np.isfinite(star.mass_msun):
            return None
        if abs(star.mass_msun - mass) <= tolerance * mass:
            return star
        if star.mass_msun < mass:
            low = star
        else:
            high = star
    if star is None or abs(star.mass_msun - mass) > tolerance * mass:
        return None
    return star


def stellar_quantities(eos, count=48, integrate_kwargs=None):
    """M_TOV, R(M), Lambda(1.4), and the central densities at 1.4 and 2.07 solar masses."""
    integrate_kwargs = {} if integrate_kwargs is None else integrate_kwargs
    branch = stable_branch(eos, count=count, integrate_kwargs=integrate_kwargs)
    maximum = branch[-1]
    curve = np.column_stack(
        [
            [star.mass_msun for star in branch],
            [star.radius_km for star in branch],
            [star.n_c for star in branch],
        ]
    )

    def at(mass):
        return star_at_mass(eos, branch, mass, integrate_kwargs=integrate_kwargs)

    return {
        "M_TOV_Msun": maximum.mass_msun,
        "R_M": curve,
        "star_1_4": at(MASS_1_4),
        "star_2_07": at(MASS_2_07),
        "crust_attached": eos.crust_attached,
        "nonmonotonic": eos.nonmonotonic,
        "acausal": eos.acausal,
    }
