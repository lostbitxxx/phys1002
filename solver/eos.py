"""Cold tabulated equations of state, with one SLy4 crust splice."""

from dataclasses import dataclass

import numpy as np

from solver.constants import M0_G_PER_FM3, rho_g_cm3_to_mev
from solver.sly4_crust import OUTER_CRUST_FM3, crust_table


@dataclass
class TableEOS:
    """Monotonic cold table. Pressures and energy densities are MeV fm^-3."""

    n: np.ndarray
    pressure: np.ndarray
    eps: np.ndarray
    crust_attached: bool
    nonmonotonic: bool
    acausal: bool

    def __post_init__(self):
        self._log_p = np.log(self.pressure)
        self._log_eps = np.log(self.eps)
        self._log_n = np.log(self.n)
        self.p_surface = float(self.pressure[0])
        self.p_max = float(self.pressure[-1])

    def eps_of_p(self, pressure):
        log_p = np.log(np.clip(pressure, self.p_surface, self.p_max))
        return np.exp(np.interp(log_p, self._log_p, self._log_eps))

    def n_of_p(self, pressure):
        log_p = np.log(np.clip(pressure, self.p_surface, self.p_max))
        return np.exp(np.interp(log_p, self._log_p, self._log_n))

    def cs2_of_p(self, pressure):
        """dP/dε on the log-log segment that contains this pressure."""
        log_p = float(np.log(np.clip(pressure, self.p_surface, self.p_max)))
        index = int(np.searchsorted(self._log_p, log_p, side="right") - 1)
        index = min(max(index, 0), len(self._log_p) - 2)
        dlog_eps = self._log_eps[index + 1] - self._log_eps[index]
        if dlog_eps == 0.0:
            return np.inf
        gamma = (self._log_p[index + 1] - self._log_p[index]) / dlog_eps
        eps = float(np.exp(np.interp(log_p, self._log_p, self._log_eps)))
        return float(np.exp(log_p) / eps * gamma)


def _segment_cs2(pressure, eps):
    """Sound speed squared at both ends of each log-log segment."""
    with np.errstate(divide="ignore", invalid="ignore"):
        gamma = np.diff(np.log(pressure)) / np.diff(np.log(eps))
    gamma = np.where(np.isfinite(gamma), gamma, np.inf)
    low = pressure[:-1] / eps[:-1] * gamma
    high = pressure[1:] / eps[1:] * gamma
    return np.concatenate([low, high])


def _thermodynamic_eps(n, pressure, n_boundary, eps_boundary):
    """Integrate d(ε/n) = P dn / n^2 from a known boundary, T = 0."""
    eps = np.empty(len(n))
    start = int(np.searchsorted(n, n_boundary))
    if start >= len(n):
        start = len(n) - 1
    eps[start] = eps_boundary * n[start] / n_boundary
    for i in range(start + 1, len(n)):
        step = 0.5 * (pressure[i] / n[i] ** 2 + pressure[i - 1] / n[i - 1] ** 2) * (
            n[i] - n[i - 1]
        )
        eps[i] = n[i] * (eps[i - 1] / n[i - 1] + step)
    return eps


def attach_crust(n, pressure, eps):
    """Splice the SLy4 crust below n_min when the table has no outer crust.

    Core rows are kept. Crust rows are those with smaller density and smaller
    pressure than the first core row, and none are taken from above the
    Douchin & Haensel crust bottom.
    """
    n = np.asarray(n, dtype=float)
    pressure = np.asarray(pressure, dtype=float)
    eps = None if eps is None else np.asarray(eps, dtype=float)
    order = np.argsort(n)
    n = n[order]
    pressure = pressure[order]
    if eps is not None:
        eps = eps[order]
    if n[0] <= OUTER_CRUST_FM3:
        return n, pressure, eps, False

    crust_n, crust_p, crust_eps = crust_table()
    keep = (crust_n < n[0]) & (crust_p < pressure[0])
    if not np.any(keep):
        return n, pressure, eps, False
    if eps is None:
        boundary = crust_eps[keep][-1] * n[0] / crust_n[keep][-1]
        eps = _thermodynamic_eps(n, pressure, n[0], boundary)
    n_out = np.concatenate([crust_n[keep], n])
    p_out = np.concatenate([crust_p[keep], pressure])
    eps_out = np.concatenate([crust_eps[keep], eps])
    return n_out, p_out, eps_out, True


def _eps_from_rest_mass(n):
    return rho_g_cm3_to_mev(n * M0_G_PER_FM3)


def make_eos(n, pressure, eps=None):
    """Build a TableEOS. Missing ε on a crustless table is integrated from the splice."""
    n = np.asarray(n, dtype=float)
    pressure = np.asarray(pressure, dtype=float)
    if eps is not None:
        eps = np.asarray(eps, dtype=float)
        if len(eps) != len(n):
            raise ValueError("energy density and density columns have different lengths")
    if len(n) < 4:
        raise ValueError("a table needs at least four rows")
    if np.any(n <= 0) or np.any(pressure <= 0):
        raise ValueError("density and pressure must be positive")

    n, pressure, eps, crust_attached = attach_crust(n, pressure, eps)
    if eps is None:
        if n[0] > OUTER_CRUST_FM3:
            raise ValueError("a P(n) table that starts in the core needs an energy-density column or a crust")
        eps = _thermodynamic_eps(n, pressure, n[0], _eps_from_rest_mass(n[0]))

    # A relative drop below 1e-8 is a flat Maxwell step or roundoff, not a
    # decrease. Those points are collapsed so pressure stays strictly increasing.
    increasing = np.ones(len(pressure), dtype=bool)
    last = 0
    nonmonotonic = False
    for index in range(1, len(pressure)):
        if n[index] <= n[last]:
            increasing[index] = False
            nonmonotonic = True
            continue
        rel_p = (pressure[index] - pressure[last]) / pressure[last]
        rel_e = (eps[index] - eps[last]) / eps[last]
        if rel_p < -1e-8 or rel_e < -1e-8:
            increasing[index] = False
            nonmonotonic = True
            continue
        if rel_p > 1e-8 and rel_e > 1e-8:
            last = index
            continue
        increasing[last] = False
        last = index
    n = n[increasing]
    pressure = pressure[increasing]
    eps = eps[increasing]
    cs2 = _segment_cs2(pressure, eps)
    acausal = bool(np.any(cs2 > 1.0))
    return TableEOS(n, pressure, eps, crust_attached, nonmonotonic, acausal)


def read_table(path, variables="n,P,eps"):
    """Read a whitespace table.

    variables is n,P,eps (energy density optional) or eps,P.
    Numbers are MeV fm^-3, and baryon density is fm^-3.
    """
    columns = [item.strip() for item in variables.split(",")]
    rows = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            text = line.split("#", 1)[0].strip()
            if not text:
                continue
            rows.append([float(item) for item in text.split()])
    data = np.asarray(rows, dtype=float)
    if data.ndim != 2 or data.shape[1] < len(columns):
        raise ValueError(f"{path} does not have columns {variables}")
    data = data[:, : len(columns)]
    named = {name: data[:, index] for index, name in enumerate(columns)}
    if "n" in named and "P" in named:
        eps = named.get("eps")
        return make_eos(named["n"], named["P"], eps)
    if "eps" in named and "P" in named:
        return _eos_from_pressure_eps(named["eps"], named["P"])
    raise ValueError("columns must be n,P,eps or eps,P")


def _eos_from_pressure_eps(eps, pressure):
    """Recover n from d ln n = dε / (ε + P), with n = ρ/m0 at the low-density end."""
    order = np.argsort(eps)
    eps = np.asarray(eps, dtype=float)[order]
    pressure = np.asarray(pressure, dtype=float)[order]
    rho0 = eps[0] / rho_g_cm3_to_mev(1.0)
    n = np.empty(len(eps))
    n[0] = rho0 / M0_G_PER_FM3
    for i in range(1, len(eps)):
        mid_eps = 0.5 * (eps[i] + eps[i - 1])
        mid_p = 0.5 * (pressure[i] + pressure[i - 1])
        n[i] = n[i - 1] * np.exp((eps[i] - eps[i - 1]) / (mid_eps + mid_p))
    return make_eos(n, pressure, eps)
