# Independent integrator check

This note records a second numerical integration of the same stellar-structure equations. It is not a second physical model, and it does not replace the catalog scores.

## How to reproduce

From the repository root, with NumPy and SciPy importable:

```bash
python3 -m solver.check_independent_integrator
```

This run used Python 3.14.3, NumPy 2.4.2, and SciPy 1.17.1. The project `.venv` does not currently contain NumPy or SciPy, so the command was the interpreter that does. The script reads `data/compose/SLY4` and `data/compose/APR` and does not rewrite `results/step5_sly_apr.txt`, `results/lambda_convergence.txt`, or `solver/tov.py`.

Outputs:

- `results/independent_integrator/comparison.json` — matched central pressures and both integrators' outputs
- `results/independent_integrator/comparison_table.csv` and `comparison_table.txt`
- `results/independent_integrator/low_mass_followup.json` — the sequence points with the largest catalog-tolerance differences, repeated at tighter tolerances

Differences below are independent minus production.

## Methods

The production integrator is `scipy.integrate.solve_ivp` with `method="DOP853"` in `solver/tov.py`. The state is \((m,\ln P,y)\), with \(y=r H'/H\). The step is adaptive (`rtol`, `atol`, `max_step`). The surface is a terminal event at the first table pressure. Catalog scores use `rtol=1e-8`, `atol=1e-10`, and `max_step=0.25` km.

The independent integrator is classical fourth-order Runge–Kutta in `solver/independent_rk4.py`. It does not call `scipy.integrate` or `integrate_star`. Each attempted step is compared with two half-steps. The estimated error of the two-half-step result is \(|y_{h/2}-y_h|/15\), and that result is kept when the estimate is inside the tolerance. The primary state is also \((m,\ln P,y)\).

The surface treatment is not the same algorithm. Runge–Kutta does not evaluate the right-hand side below the table surface. It stops when a linear estimate of the remaining shell is thinner than \(10^{-9}\) km and adds that thickness to the radius. Mass and \(y\) are left unchanged across that shell. In this run the added thickness was about \(5\times 10^{-10}\) to \(9\times 10^{-10}\) km, and the implied change in \(y\) was of the same order. DOP853 stops on a root of \(\ln P-\ln P_{\mathrm{surface}}\). A trial DOP853 step can pass the surface; the production right-hand side then replaces that pressure by the surface pressure.

## What is shared

Both calculations use the CompOSE SLy4 and APR files through `read_compose` and `make_eos`, the same log-log interpolation, and the unit conversions in `solver.constants`. Neither table received a crust splice (197 and 172 rows kept). The TOV equation, the \(\ell=2\) equation, the series start at \(r=10^{-3}\) km with \(y=2\), the surface subtraction \(4\pi R^3\varepsilon/M\), and the algebraic map from \(y\) to \(\Lambda\) are transcribed in the new module. They are the same relations as in `solver/tov.py`.

A separate DOP853 integration of that transcription, with the production tolerances and event, was compared with `integrate_star` on the constant-density star and on every SLy4 and APR headline star at the catalog and tighter settings. The mass, radius, and \(\Lambda\) differences were \(0.0\) in IEEE arithmetic. The transcription is not a second derivation. Interior \(y\) quoted as production below comes from this probe, because `integrate_star` does not return \(y\).

At a matched central pressure, \(n_c\) is `eos.n_of_p(P_c)` for both codes. It is not an output of the integrator.

`make_eos` flags the APR table `acausal=True`. The existing SLy/APR check integrates that table anyway, and so does this one.

## Constant-density star

The star is the incompressible model in `solver/check_step4.py`: circumferential radius 12 km, compactness 0.15, surface pressure \(10^{-10}\) times the central pressure. Against that analytic mass and radius, production DOP853 at the catalog setting has relative errors \(8.1\times 10^{-11}\) and \(2.7\times 10^{-11}\). Runge–Kutta relative errors are \(-1.27\times 10^{-7}\) and \(-4.21\times 10^{-8}\) at the catalog setting, and \(-5.03\times 10^{-10}\) and \(-9.02\times 10^{-11}\) at `rtol=1e-12`, `atol=1e-14`, `max_step=0.05` km.

On the Runge–Kutta nodes, the largest relative mass error against \(m=(4\pi/3)\varepsilon r^3\) is \(1.5\times 10^{-15}\). The largest relative pressure error against the Schwarzschild interior formula is \(4.6\times 10^{-3}\), at \(r=11.99989\) km, where the pressure is already near the cutoff.

Both methods give a Love number about \(1.15\times 10^{-5}\) relative to the \(C^6\) truncation of Chan, Chan, and Leung used in `check_step4`. That common offset is larger than the integrator–integrator difference in \(k_2\). The step-4 test accepts \(10^{-3}\).

## Matched central pressures

The production count=48 sequence supplies the central pressures, including the refined maximum and the pressures at which the production mass is within \(10^{-4}\) of 1.0, 1.4, and, for APR, 2.07 \(M_\odot\). SLy4 does not reach 2.07 \(M_\odot\). This run's production \(\Lambda_{1.4}\) and \(R_{1.4}\) reproduce `results/lambda_convergence.txt` to a few times \(10^{-9}\). The production maximum masses reproduce the six printed decimals in `results/step5_sly_apr.txt`.

Catalog setting, \(1.4\,M_\odot\) pressure:

| Model | Quantity | Production | Independent | Difference |
| --- | --- | --- | --- | --- |
| SLy4 | \(M\) | 1.4000271 | 1.4000271 | \(-4.03\times 10^{-8}\,M_\odot\) |
| SLy4 | \(R\) | 11.685885 km | 11.685884 km | \(-8.95\times 10^{-7}\) km |
| SLy4 | \(\Lambda\) | 298.04128 | 298.04237 | \(+1.10\times 10^{-3}\) |
| APR | \(M\) | 1.3999959 | 1.3999959 | \(-8.15\times 10^{-9}\,M_\odot\) |
| APR | \(R\) | 11.337679 km | 11.337679 km | \(-5.86\times 10^{-8}\) km |
| APR | \(\Lambda\) | 247.51658 | 247.51901 | \(+2.43\times 10^{-3}\) |

The same pressures at `rtol=1e-12`, `atol=1e-14`, `max_step=0.05` km, with both integrators tightened:

| Model | \(\Delta M\) | \(\Delta R\) | \(\Delta\Lambda\) |
| --- | --- | --- | --- |
| SLy4 | \(-1.58\times 10^{-11}\,M_\odot\) | \(-3.14\times 10^{-10}\) km | \(+9.86\times 10^{-8}\) |
| APR | \(-2.24\times 10^{-11}\,M_\odot\) | \(-4.39\times 10^{-11}\) km | \(+6.39\times 10^{-8}\) |

Maximum-mass pressure, catalog then tighter: SLy4 \(\Delta M\) goes from \(-2.53\times 10^{-8}\) to \(+1.48\times 10^{-11}\,M_\odot\), and \(\Delta\Lambda\) from \(-2.96\times 10^{-4}\) to \(+1.20\times 10^{-9}\). APR \(\Delta M\) goes from \(+1.12\times 10^{-7}\) to \(+4.37\times 10^{-12}\,M_\odot\), and \(\Delta\Lambda\) from \(+4.95\times 10^{-6}\) to \(+2.78\times 10^{-10}\). APR at its \(2.07\,M_\odot\) pressure has catalog \(\Delta R=-4.21\times 10^{-6}\) km and \(\Delta\Lambda=-5.99\times 10^{-5}\); both fall below \(10^{-9}\) in the corresponding units when tightened.

Surface \(y\) at the SLy4 \(1.4\,M_\odot\) pressure differs by \(-5.40\times 10^{-6}\) at the catalog setting and by \(-5.80\times 10^{-10}\) when tightened. The other headline stars behave the same way: catalog \(|\Delta y|\) is a few times \(10^{-6}\) to \(10^{-4}\), and the tightened value is a few times \(10^{-10}\).

Along the matched catalog sequence the rms radius difference is \(3.2\times 10^{-6}\) km for SLy4 (27 points) and \(1.6\times 10^{-4}\) km for APR (28 points). The APR rms is set by one low-mass point, below.

## Where the difference sits

On the APR \(1.4\,M_\odot\) catalog profile, relative pressure differences on samples from about 5 km to 11.3 km are \(10^{-8}\) to \(10^{-6}\). The relative mass difference stays near \(10^{-8}\). The \(5.5\%\) relative pressure difference is the outermost sample, at \(r=11.3377\) km, against a surface at 11.337679 km. The same pattern appears for the other headline stars: the maximum relative pressure difference is in the outer layer, and it drops when the tolerance is tightened (for this APR star, from \(5.5\times 10^{-2}\) to \(3.5\times 10^{-5}\)). That layer is where \(\ln P\) changes rapidly, so a sub-resolution radial offset moves \(P\) by a large fraction without moving \(M\) or \(R\) by a comparable fraction.

## Convergence, step cap, and sampling

Tightening both integrators together reduces the headline differences by orders of magnitude, as in the tables above. The catalog-level \(\Delta\Lambda_{1.4}\) of about \(10^{-3}\) is the truncation of those settings, not a fixed offset between the methods.

Changing only the independent and production `max_step` at `rtol=1e-8` and `atol=1e-10`, on the \(1.4\,M_\odot\) pressure, leaves \(\Delta\Lambda\) at a few times \(10^{-3}\): SLy4 gives \(-3.50\times 10^{-3}\) at `max_step=1` km and \(-1.18\times 10^{-4}\) at `0.05` km; APR gives \(-5.48\times 10^{-3}\) and \(-2.13\times 10^{-3}\). The step cap matters at this tolerance. It does not stop the difference from falling once `rtol` and `atol` are tightened as well.

A formulation check integrates \((m,P,y)\) instead of \((m,\ln P,y)\), with pressure scale `atol * P_surface + rtol * |P|`. At the catalog tolerance and the \(1.4\,M_\odot\) pressure, \(\Delta\Lambda\) is \(+9.2\times 10^{-4}\) for SLy4 and \(-3.3\times 10^{-3}\) for APR, the same size as the log-pressure catalog difference.

Central-pressure sampling of the production solver moves \(\Lambda_{1.4}\) by more than the integrator difference at a fixed pressure. SLy4 production \(\Lambda_{1.4}\) is 297.916 at 24 samples, 298.041 at 48, and 298.102 at 96. The 48-to-96 shift is \(+0.060\). The catalog integrator difference at the 48-sample pressure is \(+0.0011\), and at the 96-sample pressure it is \(+4.8\times 10^{-4}\). APR production values are 247.595, 247.517, and 247.575. The 48-to-96 shift is \(+0.0588\); the integrator differences at those two pressures are \(+0.0024\) and \(-0.0016\).

The production maximum mass changes in the fifth digit when the sample count changes. SLy4 goes from 2.049841 \(M_\odot\) at 48 samples to 2.049847 \(M_\odot\) at 96. APR goes from 2.188432 at 24 samples to 2.188517 at 48. The catalog integrator difference in \(M_{\rm TOV}\) at the 48-sample pressure is \(10^{-8}\) to \(10^{-7}\,M_\odot\).

## Largest sequence differences

The largest absolute \(\Lambda\) differences on the catalog sequence are not at \(1.4\,M_\odot\).

- SLy4, \(P_c=0.854\) MeV fm\(^{-3}\), \(M=0.0981\,M_\odot\), \(\Lambda=4.794\times 10^{9}\). Catalog \(\Delta R=+1.11\times 10^{-6}\) km and \(\Delta\Lambda=+2.81\times 10^{4}\) (relative \(5.86\times 10^{-6}\)). At the tighter setting, \(\Delta R=+6.20\times 10^{-9}\) km and the relative \(\Lambda\) difference is \(-2.65\times 10^{-7}\).
- SLy4, \(P_c=1.140\) MeV fm\(^{-3}\), \(M=0.1108\,M_\odot\). Catalog \(\Delta R=-9.94\times 10^{-6}\) km (the largest SLy4 radius difference) and relative \(\Delta\Lambda=-3.17\times 10^{-5}\). Tighter: \(\Delta R=+4.39\times 10^{-9}\) km and relative \(\Delta\Lambda=+5.97\times 10^{-8}\).
- APR, \(P_c=0.981\) MeV fm\(^{-3}\), \(M=0.1049\,M_\odot\), \(R\approx 56.40\) km, \(\Lambda=9.392\times 10^{8}\). This point has both the largest APR radius difference and the largest absolute \(\Lambda\) difference: catalog \(\Delta R=+8.22\times 10^{-4}\) km and \(\Delta\Lambda=+8.08\times 10^{4}\) (relative \(8.60\times 10^{-5}\)). Tight: \(\Delta R=+1.39\times 10^{-7}\) km and relative \(\Delta\Lambda=+2.86\times 10^{-6}\). Tighter: \(\Delta R=+8.28\times 10^{-9}\) km and relative \(\Delta\Lambda=-8.40\times 10^{-8}\).

The absolute \(\Lambda\) gap is large because \(\Lambda\) is \(10^{8}\)–\(10^{9}\). The relative gap falls as the tolerance is tightened, and the radius gap falls with it. These stars are far below the masses used for the baseline cuts.

During the APR count=24 and count=96 production sequences, `solver/tov.py` emitted `RuntimeWarning: overflow encountered in exp` on `pressure = np.exp(log_p)`. That line already replaces a non-finite pressure by the surface pressure. The sampling results above are finite. The production solver was not changed.

## Limitation

The check tests the stepper on one equation of state representation, one central series, and one surface correction. Agreement with DOP853, including exact agreement of the DOP853 probe with `integrate_star`, says the new stepper is solving that initial-value problem. It does not independently test the equation of state, the crust, or the observational cuts.
