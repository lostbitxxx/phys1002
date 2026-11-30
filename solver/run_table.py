"""Read one cold table and write M_TOV, R(M), Lambda(1.4), and two central densities.

No catalog model is scored. Example:

    python -m solver.run_table table.txt --rm-out table_RM.txt
"""

import argparse

import numpy as np

from solver.eos import read_table
from solver.sequence import stellar_quantities


def _field(star, name):
    if star is None or not np.isfinite(getattr(star, name)):
        return "undefined"
    return f"{getattr(star, name):.8e}"


def write_quantities(eos, rm_path, count):
    result = stellar_quantities(eos, count=count)
    curve = result["R_M"]
    header = "M_Msun R_km n_c_fm-3"
    np.savetxt(rm_path, curve, header=header)
    star_14 = result["star_1_4"]
    star_207 = result["star_2_07"]
    lines = [
        f"M_TOV_Msun {result['M_TOV_Msun']:.8e}",
        f"Lambda_1.4 {_field(star_14, 'lambda_dimless')}",
        f"n_c_1.4_fm-3 {_field(star_14, 'n_c')}",
        f"n_c_2.07_fm-3 {_field(star_207, 'n_c')}",
        f"crust_attached {str(result['crust_attached']).lower()}",
        f"nonmonotonic {str(result['nonmonotonic']).lower()}",
        f"acausal {str(result['acausal']).lower()}",
        f"R_M_file {rm_path}",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", help="whitespace table of n,P[,eps] or, with --variables eps,P, energy density and pressure")
    parser.add_argument("--variables", default="n,P,eps", help="column names: n,P,eps or eps,P")
    parser.add_argument("--rm-out", required=True, help="path for the M, R, central-density curve")
    parser.add_argument("--count", type=int, default=48, help="number of central pressures on the sequence")
    args = parser.parse_args()
    eos = read_table(args.table, variables=args.variables)
    print(write_quantities(eos, args.rm_out, args.count), end="")


if __name__ == "__main__":
    main()
