"""SLy4 crust used when a core table does not already reach the outer crust.

The inner crust is the SLy model of Douchin & Haensel, Astron. Astrophys.
380, 151 (2001). Their Table 3 starts at neutron drip, so the outer crust
is the low-density part of the analytical representation in Haensel &
Potekhin, Astron. Astrophys. 428, 191 (2004): Baym, Pethick & Sutherland
(1971) below 1e8 g cm^-3 and Haensel & Pichon (1994) up to 5e10 g cm^-3,
then the Douchin & Haensel SLy table. The fit is not used above the
bottom edge of the inner crust in Douchin & Haensel Table 3.
"""

import numpy as np

from solver.constants import M0_G_PER_FM3, pressure_dyn_to_mev, rho_g_cm3_to_mev

# Douchin & Haensel (2001), Table 3, last inner-crust row: bottom of the crust.
N_CRUST_BOTTOM_FM3 = 7.5959e-2
# A table that already reaches this density has its own outer crust.
OUTER_CRUST_FM3 = 1e-4
# Fit (14) is the cold one-parameter EOS above this density.
RHO_CRUST_START_G_CM3 = 1e6

# Haensel & Potekhin (2004), Table 1, SLy column of equation (14).
_A = np.array(
    [
        6.22,
        6.121,
        0.005925,
        0.16326,
        6.48,
        11.4971,
        19.105,
        0.8938,
        6.54,
        11.4950,
        -22.775,
        1.5707,
        4.3,
        14.08,
        27.80,
        -1.653,
        1.50,
        14.67,
    ]
)

# Haensel & Potekhin (2004), Table 2, SLy column of equation (15).
_P = np.array([0.423, 2.42, 0.031, 0.78, 0.238, 0.912, 3.674])


def _f0(x):
    x = np.asarray(x, dtype=float)
    out = np.empty(np.shape(x), dtype=float)
    positive = x >= 0
    out[positive] = np.exp(-x[positive]) / (1.0 + np.exp(-x[positive]))
    out[~positive] = 1.0 / (np.exp(x[~positive]) + 1.0)
    return out


def rho_g_cm3(n_fm3):
    """Mass-energy density over c^2 from Haensel & Potekhin equation (15)."""
    n = np.asarray(n_fm3, dtype=float)
    logn = np.log10(n)
    fermi = _f0(-_P[5] * (logn + _P[6]))
    core = _f0(_P[5] * (logn + _P[6]))
    ratio = 1.0 + (_P[0] * n ** _P[1] + _P[2] * n ** _P[3]) / (1.0 + _P[4] * n) ** 2 * fermi
    ratio = ratio + n / (8e-6 + 2.1 * n**0.585) * core
    return ratio * n * M0_G_PER_FM3


def pressure_dyn_cm2(rho):
    """Pressure from Haensel & Potekhin equation (14). rho is in g cm^-3."""
    xi = np.log10(np.asarray(rho, dtype=float))
    zeta = (
        (_A[0] + _A[1] * xi + _A[2] * xi**3) / (1.0 + _A[3] * xi) * _f0(_A[4] * (xi - _A[5]))
        + (_A[6] + _A[7] * xi) * _f0(_A[8] * (_A[9] - xi))
        + (_A[10] + _A[11] * xi) * _f0(_A[12] * (_A[13] - xi))
        + (_A[14] + _A[15] * xi) * _f0(_A[16] * (_A[17] - xi))
    )
    return 10.0**zeta


def crust_table(n_points=240):
    """Return n, P, and energy density of the crust, in fm^-3 and MeV fm^-3.

    The density grid runs from 1e6 g cm^-3 to the Douchin & Haensel crust bottom.
    """
    n_start = RHO_CRUST_START_G_CM3 / M0_G_PER_FM3
    n = np.geomspace(n_start, N_CRUST_BOTTOM_FM3, n_points)
    rho = rho_g_cm3(n)
    pressure = pressure_dyn_to_mev(pressure_dyn_cm2(rho))
    # Haensel & Potekhin eq. (2): keep the fit density at the outer edge and
    # rebuild the energy density so the cold relation holds at higher n.
    eps = rho_g_cm3_to_mev(rho)
    for index in range(1, len(n)):
        step = 0.5 * (
            pressure[index] / n[index] ** 2 + pressure[index - 1] / n[index - 1] ** 2
        ) * (n[index] - n[index - 1])
        eps[index] = n[index] * (eps[index - 1] / n[index - 1] + step)
    return n, pressure, eps
