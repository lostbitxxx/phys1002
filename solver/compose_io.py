"""Turn one CompOSE cold table into n, P, and energy density.

CompOSE stores baryon density in eos.nb and the thermodynamic rows in
eos.thermo. The first thermo line is the neutron and proton masses in MeV.
Each later line is i_T, i_n, i_Y, then Q1...Q7. Pressure is Q1 times n_B.
Energy density, including rest mass, is n_B * m_n * (1 + Q7). Both are in
MeV fm^-3 when n_B is in fm^-3. This is the cold beta-equilibrium table:
one charge fraction, zero temperature.
"""

from pathlib import Path

import numpy as np


def _numbers(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        text = line.split("#", 1)[0].strip()
        if text:
            rows.append([float(item) for item in text.split()])
    return rows


def read_compose(directory):
    """Return n, P, eps, and the neutron mass used in the energy density."""
    directory = Path(directory)
    nb_rows = _numbers(directory / "eos.nb")
    if len(nb_rows) < 3 or len(nb_rows[0]) != 1 or len(nb_rows[1]) != 1:
        raise ValueError(f"{directory} eos.nb is not a CompOSE density grid")
    index_base = int(nb_rows[0][0])
    stated_count = int(nb_rows[1][0])
    density = np.array([row[0] for row in nb_rows[2:]], dtype=float)
    if stated_count != len(density):
        # SLy4's eos.nb says 196 and then lists 197 densities; eos.pdf says 197.
        if abs(stated_count - len(density)) > 1:
            raise ValueError(
                f"{directory} eos.nb count {stated_count} does not match {len(density)} values"
            )
    thermo = _numbers(directory / "eos.thermo")
    neutron_mass = float(thermo[0][0])
    n_values = []
    pressure = []
    energy = []
    for row in thermo[1:]:
        if len(row) < 10:
            raise ValueError(f"{directory} eos.thermo row is short")
        index = int(row[1]) - index_base
        if index < 0 or index >= len(density):
            raise ValueError(f"{directory} density index {int(row[1])} is outside eos.nb")
        n_b = float(density[index])
        q1 = float(row[3])
        q7 = float(row[9])
        n_values.append(n_b)
        pressure.append(q1 * n_b)
        energy.append(n_b * neutron_mass * (1.0 + q7))
    n_values = np.asarray(n_values, dtype=float)
    pressure = np.asarray(pressure, dtype=float)
    energy = np.asarray(energy, dtype=float)
    order = np.argsort(n_values)
    return n_values[order], pressure[order], energy[order], neutron_mass


def write_table(path, n_values, pressure, energy):
    """Write the solver's three-column order: n, P, eps."""
    table = np.column_stack([n_values, pressure, energy])
    header = "n_B[fm^-3] P[MeV fm^-3] eps[MeV fm^-3]"
    np.savetxt(path, table, header=header)
