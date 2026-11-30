"""One nonrotating star: the TOV equation and the l=2 tidal equation."""

import numpy as np
from scipy.integrate import solve_ivp

from solver.constants import km2_to_mev, mass_km_to_msun, mev_to_km2


class Star:
    def __init__(self, mass_msun, radius_km, lambda_dimless, n_c, p_c_mev):
        self.mass_msun = mass_msun
        self.radius_km = radius_km
        self.lambda_dimless = lambda_dimless
        self.n_c = n_c
        self.p_c_mev = p_c_mev


def _love_number(compactness, y_radius):
    """k2 from the surface value of r H'/H. compactness is M/R in geometric units."""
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


def integrate_star(eos, p_c_mev, rtol=1e-8, atol=1e-10, max_step=0.25):
    """Integrate one star from a central pressure in MeV fm^-3.

    Returns None if the pressure does not reach the surface of the table.
    rtol, atol, and max_step are passed to the DOP853 integrator; the
    catalog scores use the defaults.
    """
    if p_c_mev <= eos.p_surface or p_c_mev > eos.p_max:
        return None
    p_c = mev_to_km2(p_c_mev)
    p_stop = mev_to_km2(eos.p_surface)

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

    def derivatives(radius, state):
        mass, log_p, y_value = state
        pressure = np.exp(log_p)
        # A step can pass the surface, where exp(log p) underflows.
        if not np.isfinite(pressure) or pressure < p_stop:
            pressure = p_stop
        energy = eps_of_p(pressure)
        metric = 1.0 - 2.0 * mass / radius
        if metric <= 0.0:
            return [0.0, 0.0, 0.0]
        mass_term = mass + 4.0 * np.pi * radius**3 * pressure
        dpressure = -(energy + pressure) * mass_term / (radius * radius * metric)
        redshift = 2.0 * mass_term / (radius * radius * metric)
        sound = cs2_of_p(pressure)
        enthalpy_over_cs2 = 0.0 if not np.isfinite(sound) or sound <= 0.0 else (energy + pressure) / sound
        one_minus = 1.0 / metric
        source = 4.0 * np.pi * one_minus * (5.0 * energy + 9.0 * pressure + enthalpy_over_cs2)
        source = source - 6.0 * one_minus / radius**2 - redshift**2
        dy = (
            -y_value**2
            - y_value * one_minus * (1.0 + 4.0 * np.pi * radius**2 * (pressure - energy))
            - radius**2 * source
        ) / radius
        return [4.0 * np.pi * radius**2 * energy, dpressure / pressure, dy]

    def surface(radius, state):
        return state[1] - np.log(p_stop)

    surface.terminal = True
    surface.direction = -1.0
    solution = solve_ivp(
        derivatives,
        (radius0, 80.0),
        [mass0, np.log(pressure0), 2.0],
        method="DOP853",
        rtol=rtol,
        atol=atol,
        events=surface,
        max_step=max_step,
    )
    if solution.t_events[0].size == 0:
        return None
    radius = float(solution.t_events[0][0])
    mass, _, y_value = solution.y_events[0][0]
    mass = float(mass)
    y_value = float(y_value)
    if mass <= 0.0 or radius <= 2.0 * mass:
        return None
    energy_surface = eps_of_p(p_stop)
    y_value = y_value - 4.0 * np.pi * radius**3 * energy_surface / mass
    compactness = mass / radius
    k2 = _love_number(compactness, y_value)
    if not np.isfinite(k2) or k2 <= 0.0:
        tidal = np.nan
    else:
        tidal = (2.0 / 3.0) * k2 / compactness**5
    return Star(
        mass_km_to_msun(mass),
        radius,
        float(tidal),
        float(eos.n_of_p(p_c_mev)),
        float(p_c_mev),
    )
