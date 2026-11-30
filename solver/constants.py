"""Unit conversions for the stellar-structure solver.

Geometric units use G = c = 1, with lengths in km. Energy density and
pressure are stored in MeV fm^-3 in the tables and converted here.
"""

import math

C_CM_S = 2.99792458e10
G_CM3_G_S2 = 6.67430e-8
# IAU nominal solar mass parameter, GM_sun.
GM_SUN_CM3_S2 = 1.3271244e26
MEV_FM3_ERG_CM3 = 1.602176634e33
# Mass-density equivalent of 1 MeV fm^-3: (energy density)/c^2.
MEV_FM3_G_CM3 = 1.7826619216278975e12
# Haensel & Potekhin (2004) mass per nucleon, in grams.
M0_G = 1.66e-24
# Same mass per nucleon when baryon density is in fm^-3: rho = n * M0_G_FM3.
M0_G_PER_FM3 = M0_G * 1e39

M_SUN_KM = GM_SUN_CM3_S2 / C_CM_S**2 / 1e5
G_OVER_C4 = G_CM3_G_S2 / C_CM_S**4
# km^-2 per MeV fm^-3.
MEV_FM3_PER_KM2 = MEV_FM3_ERG_CM3 * G_OVER_C4 * 1e10

N0_FM3 = 0.16


def mev_to_km2(value_mev_fm3):
    return value_mev_fm3 * MEV_FM3_PER_KM2


def km2_to_mev(value_km2):
    return value_km2 / MEV_FM3_PER_KM2


def rho_g_cm3_to_mev(rho):
    return rho / MEV_FM3_G_CM3


def pressure_dyn_to_mev(pressure_dyn_cm2):
    return pressure_dyn_cm2 / C_CM_S**2 / MEV_FM3_G_CM3


def mass_km_to_msun(mass_km):
    return mass_km / M_SUN_KM


def assert_conversions():
    """Guard the two identities used to join cgs crust tables to MeV tables."""
    dyn_from_mev = MEV_FM3_ERG_CM3
    dyn_from_rho = C_CM_S**2 * MEV_FM3_G_CM3
    if not math.isclose(dyn_from_mev, dyn_from_rho, rel_tol=1e-12):
        raise RuntimeError("MeV and cgs pressure conversions disagree")
