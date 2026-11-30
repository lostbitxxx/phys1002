"""Score the kept CompOSE catalog on the four baseline cuts.

A model with maximum mass below 1.4 solar masses has no Lambda(1.4) and fails
the tidal cut. A model below 2.07 solar masses has no central density at that
mass and fails J0740, which asks for the radius at 2.073. The mass floor stays
2.01. Boundary flags record where the step-5 solver tolerance touches an
endpoint. They do not change the pass.

Non-monotonic and acausal tables are rejected before the four cuts and are
left out of the leave-one-out counts.
"""

import csv
import json
import re
import subprocess
import traceback
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from solver.compose_io import read_compose, write_table
from solver.eos import make_eos
from solver.sequence import stable_branch, star_at_mass

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "compose_inclusion.md"
CACHE = ROOT / "catalog" / "compose_html_cache"
DATA = ROOT / "data" / "catalog"
MODELS = ROOT / "results" / "models"
CURVES = ROOT / "results" / "curves"
SCORES = ROOT / "results" / "scores.csv"
COUNTS = ROOT / "results" / "leave_one_out.txt"
BASE = "https://compose.obspm.fr"

LAMBDA_LO = 70.0
LAMBDA_HI = 580.0
MASS_MIN = 2.01
MASS_LAMBDA = 1.4
MASS_HIGH = 2.07
MASS_J0437 = 1.418
MASS_J0740 = 2.073
R_J0437 = (10.73, 12.31)
R_J0740 = (11.61, 13.77)
# Largest |solver - CompOSE eos.mr| from results/step5_sly_apr.txt.
TOL_M = 3.856697e-3
TOL_R_LOW = 2.860651e-2
TOL_R_HIGH = 3.339940e-2

FIELDS = [
    "id",
    "name",
    "family",
    "status",
    "crust_attached",
    "nonmonotonic",
    "acausal",
    "M_TOV",
    "Lambda_1.4",
    "R_1.418",
    "R_2.073",
    "n_c_1.4",
    "n_c_2.07",
    "pass_tidal",
    "pass_mass",
    "pass_j0437",
    "pass_j0740",
    "pass_baseline",
    "flag_mass",
    "flag_j0437",
    "flag_j0740",
    "error",
]


class NotColdSlice(Exception):
    """The file is not one cold, one-point-per-density table."""


def kept_models():
    """Read the kept table in the inclusion list. Dropped rows are not read."""
    rows = []
    in_kept = False
    for line in CATALOG.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_kept = line.strip() == "## Kept"
            continue
        if not in_kept or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 3 or cells[1] in {"ID", "---"} or set(cells[1]) <= {"-"}:
            continue
        rows.append({"name": cells[0], "id": int(cells[1]), "family": cells[2]})
    if len(rows) != 109:
        raise RuntimeError(f"the kept list has {len(rows)} rows, not 109")
    return rows


def thermo_url(compose_id):
    html = (CACHE / f"{compose_id}.html").read_text(encoding="utf-8", errors="replace")
    match = re.search(r'href="(/download/[^"]*?eos\.thermo)"', html)
    if match is None:
        raise RuntimeError(f"CompOSE id {compose_id} has no eos.thermo link")
    return BASE + match.group(1)


def _download(url, path):
    if path.exists() and path.stat().st_size > 0:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["curl", "-fsSL", "--retry", "3", "--retry-delay", "1", "-o", str(path), url],
        check=True,
        timeout=180,
    )


def download_model(model):
    page = thermo_url(model["id"])
    directory = DATA / str(model["id"])
    directory.mkdir(parents=True, exist_ok=True)
    for name in ("eos.thermo", "eos.nb", "eos.t", "eos.yq"):
        _download(page.replace("eos.thermo", name), directory / name)
    return model["id"]


def _assert_cold_slice(directory, n_values, thermo_rows):
    temperatures = {int(row[0]) for row in thermo_rows}
    if len(temperatures) != 1:
        raise NotColdSlice(f"{directory} has more than one temperature index")
    indexes = [int(row[1]) for row in thermo_rows]
    if len(indexes) != len(set(indexes)):
        raise NotColdSlice(f"{directory} repeats a density index")
    if len(n_values) != len(np.unique(n_values)):
        raise NotColdSlice(f"{directory} has two rows at one density")


def integrate_model(model):
    """Integrate one table. Returns a score row and does not write the catalog file."""
    directory = DATA / str(model["id"])
    row = {key: "" for key in FIELDS}
    row.update({"id": model["id"], "name": model["name"], "family": model["family"]})
    try:
        n_values, pressure, energy, _neutron_mass = read_compose(directory)
        thermo = []
        for line in (directory / "eos.thermo").read_text(encoding="utf-8").splitlines()[1:]:
            text = line.split("#", 1)[0].strip()
            if text:
                thermo.append([float(item) for item in text.split()])
        _assert_cold_slice(directory, n_values, thermo)
        if np.any(energy <= 0):
            raise ValueError("energy density is not positive")
        table_path = directory / "table_nPe.txt"
        write_table(table_path, n_values, pressure, energy)
        eos = make_eos(n_values, pressure, energy)
        row["crust_attached"] = str(eos.crust_attached).lower()
        row["nonmonotonic"] = str(eos.nonmonotonic).lower()
        row["acausal"] = str(eos.acausal).lower()
        if eos.nonmonotonic or eos.acausal:
            row["status"] = "rejected_table"
            return row
        branch = stable_branch(eos, count=48)
        maximum = branch[-1]
        curve = np.column_stack(
            [
                [star.mass_msun for star in branch],
                [star.radius_km for star in branch],
                [star.n_c for star in branch],
            ]
        )
        CURVES.mkdir(parents=True, exist_ok=True)
        np.savetxt(
            CURVES / f"{model['id']}.txt",
            curve,
            header="M_Msun R_km n_c_fm-3",
        )
        stars = {
            mass: star_at_mass(eos, branch, mass)
            for mass in (MASS_LAMBDA, MASS_J0437, MASS_HIGH, MASS_J0740)
        }
        row["M_TOV"] = f"{maximum.mass_msun:.8e}"
        _fill_star(row, "Lambda_1.4", "n_c_1.4", stars[MASS_LAMBDA], "lambda_dimless", "n_c")
        _fill_radius(row, "R_1.418", stars[MASS_J0437])
        _fill_star(row, None, "n_c_2.07", stars[MASS_HIGH], None, "n_c")
        _fill_radius(row, "R_2.073", stars[MASS_J0740])
        _apply_cuts(row)
        row["status"] = "scored"
    except NotColdSlice as exc:
        row["status"] = "not_cold_slice"
        row["error"] = str(exc)
    except Exception as exc:
        row["status"] = "failed"
        row["error"] = f"{exc.__class__.__name__}: {exc}"
        row["traceback"] = traceback.format_exc(limit=8)
    return row


def _fill_star(row, primary, density_key, star, primary_attr, density_attr):
    if star is None or not np.isfinite(getattr(star, density_attr)):
        row[density_key] = "undefined"
    else:
        row[density_key] = f"{getattr(star, density_attr):.8e}"
    if primary is None:
        return
    if star is None or not np.isfinite(getattr(star, primary_attr)):
        row[primary] = "undefined"
    else:
        row[primary] = f"{getattr(star, primary_attr):.8e}"


def _fill_radius(row, key, star):
    if star is None or not np.isfinite(star.radius_km):
        row[key] = "undefined"
    else:
        row[key] = f"{star.radius_km:.8e}"


def _number(text):
    if text in {"", "undefined"}:
        return None
    return float(text)


def _inside(value, low, high):
    return value is not None and low <= value <= high


def _apply_cuts(row):
    """Pass or fail from the stored numbers. Undefined quantities fail their cut."""
    mass = _number(row["M_TOV"])
    tidal = _number(row["Lambda_1.4"])
    radius_low = _number(row["R_1.418"])
    radius_high = _number(row["R_2.073"])
    # Below 1.4 the tidal deformability is undefined, so the tidal cut fails.
    row["pass_tidal"] = str(mass is not None and mass >= MASS_LAMBDA and _inside(tidal, LAMBDA_LO, LAMBDA_HI)).lower()
    row["pass_mass"] = str(mass is not None and mass >= MASS_MIN).lower()
    row["pass_j0437"] = str(
        mass is not None and mass >= MASS_J0437 and _inside(radius_low, *R_J0437)
    ).lower()
    # Below 2.07 the central density at 2.07 is undefined. J0740 needs 2.073.
    row["pass_j0740"] = str(
        mass is not None and mass >= MASS_HIGH and mass >= MASS_J0740 and _inside(radius_high, *R_J0740)
    ).lower()
    passes = [row["pass_tidal"], row["pass_mass"], row["pass_j0437"], row["pass_j0740"]]
    row["pass_baseline"] = str(all(item == "true" for item in passes)).lower()
    row["flag_mass"] = str(mass is not None and abs(mass - MASS_MIN) <= TOL_M).lower()
    row["flag_j0437"] = str(
        radius_low is not None
        and (abs(radius_low - R_J0437[0]) <= TOL_R_LOW or abs(radius_low - R_J0437[1]) <= TOL_R_LOW)
    ).lower()
    row["flag_j0740"] = str(
        radius_high is not None
        and (abs(radius_high - R_J0740[0]) <= TOL_R_HIGH or abs(radius_high - R_J0740[1]) <= TOL_R_HIGH)
    ).lower()


def _worker(model):
    path = MODELS / f"{model['id']}.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved.get("status") in {"scored", "rejected_table", "not_cold_slice"}:
            return saved
    row = integrate_model(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    serializable = {key: row.get(key, "") for key in FIELDS}
    if "traceback" in row:
        serializable["traceback"] = row["traceback"]
    path.write_text(json.dumps(serializable, indent=2), encoding="utf-8")
    return serializable


def _passes(row, key):
    return row.get(key) == "true"


def leave_one_out(rows):
    """Count scored models that fail exactly one of the four cuts."""
    cuts = ("pass_tidal", "pass_mass", "pass_j0437", "pass_j0740")
    labels = {
        "pass_tidal": "tidal",
        "pass_mass": "mass",
        "pass_j0437": "J0437",
        "pass_j0740": "J0740",
    }
    families = ("nucleonic", "hyperonic", "hybrid")
    table = {family: {label: 0 for label in labels.values()} for family in families}
    table_overlap = {family: 0 for family in families}
    baseline = {family: 0 for family in families}
    scored = {family: 0 for family in families}
    for row in rows:
        if row.get("status") != "scored":
            continue
        family = row["family"]
        scored[family] += 1
        failed = [key for key in cuts if not _passes(row, key)]
        if _passes(row, "pass_baseline"):
            baseline[family] += 1
        if len(failed) == 1:
            table[family][labels[failed[0]]] += 1
        if (not _passes(row, "pass_j0437")) and (not _passes(row, "pass_tidal")):
            table_overlap[family] += 1
    return table, table_overlap, baseline, scored


def _recompute_one(row):
    """Independent inequalities, so a shared helper cannot hide a bookkeeping error."""
    mass = float(row["M_TOV"])
    tidal = None if row["Lambda_1.4"] == "undefined" else float(row["Lambda_1.4"])
    low = None if row["R_1.418"] == "undefined" else float(row["R_1.418"])
    high = None if row["R_2.073"] == "undefined" else float(row["R_2.073"])
    tidal_pass = mass >= 1.4 and tidal is not None and 70.0 <= tidal <= 580.0
    mass_pass = mass >= 2.01
    j0437_pass = mass >= 1.418 and low is not None and 10.73 <= low <= 12.31
    j0740_pass = mass >= 2.07 and mass >= 2.073 and high is not None and 11.61 <= high <= 13.77
    stored = (
        row["pass_tidal"] == "true",
        row["pass_mass"] == "true",
        row["pass_j0437"] == "true",
        row["pass_j0740"] == "true",
    )
    fresh = (tidal_pass, mass_pass, j0437_pass, j0740_pass)
    if stored != fresh:
        raise RuntimeError(f"id {row['id']} stored cuts {stored} do not match {fresh}")


def _write_counts(rows):
    table, overlap, baseline, scored = leave_one_out(rows)
    # Second pass, added by hand from the same rows, one family at a time.
    hand = {family: {"tidal": 0, "mass": 0, "J0437": 0, "J0740": 0} for family in table}
    for row in rows:
        if row.get("status") != "scored":
            continue
        flags = [
            ("tidal", row["pass_tidal"] == "true"),
            ("mass", row["pass_mass"] == "true"),
            ("J0437", row["pass_j0437"] == "true"),
            ("J0740", row["pass_j0740"] == "true"),
        ]
        missed = [name for name, passed in flags if not passed]
        if len(missed) == 1:
            hand[row["family"]][missed[0]] += 1
    if hand != table:
        raise RuntimeError("the two leave-one-out additions disagree")
    scored_rows = [row for row in rows if row.get("status") == "scored"]
    if not scored_rows:
        raise RuntimeError("no model was scored")
    _recompute_one(scored_rows[0])
    lines = [
        "Leave-one-out counts are scored models that fail exactly one cut and pass the other three.",
        "J0437 and tidal overlap counts models that fail both, whatever the other two cuts do.",
        "Rejected non-monotonic or acausal tables are not in these counts.",
        "family scored baseline fail_only_tidal fail_only_mass fail_only_J0437 fail_only_J0740 both_J0437_and_tidal",
    ]
    for family in ("nucleonic", "hyperonic", "hybrid"):
        counts = table[family]
        lines.append(
            f"{family} {scored[family]} {baseline[family]} "
            f"{counts['tidal']} {counts['mass']} {counts['J0437']} {counts['J0740']} {overlap[family]}"
        )
    rejected = sum(row.get("status") == "rejected_table" for row in rows)
    failed = sum(row.get("status") == "failed" for row in rows)
    cold = sum(row.get("status") == "not_cold_slice" for row in rows)
    lines.append(f"rejected_table {rejected}")
    lines.append(f"failed {failed}")
    lines.append(f"not_cold_slice {cold}")
    lines.append(f"verified_id {scored_rows[0]['id']}")
    text = "\n".join(lines) + "\n"
    COUNTS.write_text(text, encoding="utf-8")
    return text


def main():
    models = kept_models()
    print(f"downloading {len(models)} tables", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(download_model, model) for model in models]
        done = 0
        for future in as_completed(futures):
            future.result()
            done += 1
            if done % 20 == 0 or done == len(models):
                print(f"downloaded {done}", flush=True)
    print("integrating", flush=True)
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(_worker, model): model for model in models}
        done = 0
        for future in as_completed(futures):
            row = future.result()
            rows.append(row)
            done += 1
            print(f"{done} {row['id']} {row['status']} {row.get('error', '')}", flush=True)
    rows.sort(key=lambda row: row["id"])
    with SCORES.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(_write_counts(rows), end="")


if __name__ == "__main__":
    main()
