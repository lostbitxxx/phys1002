#!/usr/bin/env python3
"""Fetch CompOSE detail pages and copy Particles, nb min, nb max, Abstract, and References.

Each field is taken from the HTML at https://compose.obspm.fr/eos/<id>.
The family index is used only to discover those ids. Its particle codes and
density columns are not copied: that JSON rounds nb min / nb max and can
null a particle code that the detail page still prints.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup, Comment, NavigableString

BASE = "https://compose.obspm.fr"
INDEX_URL = f"{BASE}/table/data/"
COLD_NS_FAMILY = "Cold Neutron Star EoS"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = ROOT / "compose_html_fields.csv"
DEFAULT_MD = ROOT / "compose_html_fields.md"
DEFAULT_CACHE = ROOT / "compose_html_cache"

COLUMNS = [
    "compose_id",
    "name",
    "particles",
    "nb_min",
    "nb_max",
    "abstract",
    "references",
    "reference_links",
    "page_url",
    "http_status",
    "missing_fields",
    "error",
    "retrieved_utc",
]

FIELD_LABELS = {
    "particles": "Particles",
    "nb_min": "nb min",
    "nb_max": "nb max",
    "abstract": "Abstract",
    "references": "References",
}


class RateLimiter:
    def __init__(self, min_interval: float) -> None:
        self.min_interval = min_interval
        self._lock = threading.Lock()
        self._next = 0.0

    def wait(self) -> None:
        with self._lock:
            now = time.monotonic()
            if now < self._next:
                time.sleep(self._next - now)
            self._next = time.monotonic() + self.min_interval


def normalize_text(node) -> str:
    """Join the text nodes as printed, then collapse whitespace."""
    chunks: list[str] = []
    for child in node.descendants:
        if not isinstance(child, NavigableString) or isinstance(child, Comment):
            continue
        parent = child.parent
        if parent is not None and parent.name in {"script", "style", "i"}:
            continue
        chunks.append(str(child).replace("\xa0", " "))
    return re.sub(r"\s+", " ", "".join(chunks)).strip()


def cell_value(soup: BeautifulSoup, label: str) -> str | None:
    for table in soup.select("table.w3-table-all"):
        for row in table.find_all("tr"):
            cells = row.find_all("td", recursive=False)
            if len(cells) < 3:
                continue
            if cells[0].get_text(strip=True) != label:
                continue
            if cells[1].get_text(strip=True) != "=":
                continue
            return cells[2].get_text(strip=True)
    return None


def abstract_text(soup: BeautifulSoup) -> str | None:
    node = soup.select_one("#abstract_text")
    if node is None:
        return None
    return normalize_text(node)


def reference_blocks(soup: BeautifulSoup) -> tuple[str | None, str | None]:
    heading = None
    for header in soup.find_all("h3"):
        if header.get_text(strip=True) == "References":
            heading = header
            break
    if heading is None:
        return None, None
    box = heading.find_next("div", class_="sub_detail_section")
    if box is None:
        return None, None

    lists = box.find_all("ul", class_="reference_list")
    titles = box.find_all("h4")
    citations: list[str] = []
    links: list[str] = []
    for index, ref_list in enumerate(lists):
        section = titles[index].get_text(strip=True) if index < len(titles) else ""
        prefix = ""
        if len(lists) > 1 and section:
            prefix = section.rstrip(":") + ": "
        for item in ref_list.find_all("li", recursive=False):
            anchor = item.select_one("a.reference")
            href = ""
            if anchor is not None:
                href = (anchor.get("href") or "").strip()
            text = normalize_text(item)
            if prefix:
                text = prefix + text
            citations.append(text)
            links.append(href)
    return " ; ".join(citations), " ; ".join(links)


def model_name(soup: BeautifulSoup) -> str:
    article = soup.find("article")
    scope = article if article is not None else soup
    heading = scope.find("h2")
    if heading is None:
        return ""
    return heading.get_text(strip=True)


def parse_eos_html(html: str, compose_id: int, page_url: str, retrieved_utc: str) -> dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    particles = cell_value(soup, "Particles")
    nb_min = cell_value(soup, "nb min")
    nb_max = cell_value(soup, "nb max")
    abstract = abstract_text(soup)
    references, reference_links = reference_blocks(soup)

    found = {
        "particles": particles,
        "nb_min": nb_min,
        "nb_max": nb_max,
        "abstract": abstract,
        "references": references,
    }
    missing = [FIELD_LABELS[key] for key, value in found.items() if value is None]
    return {
        "compose_id": str(compose_id),
        "name": model_name(soup),
        "particles": particles or "",
        "nb_min": nb_min or "",
        "nb_max": nb_max or "",
        "abstract": abstract or "",
        "references": references or "",
        "reference_links": reference_links or "",
        "page_url": page_url,
        "http_status": "",
        "missing_fields": ", ".join(missing),
        "error": "",
        "retrieved_utc": retrieved_utc,
    }


def session() -> requests.Session:
    client = requests.Session()
    client.headers.update(
        {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
        }
    )
    return client


def list_family_ids(client: requests.Session, family: int) -> list[int]:
    """Collect /eos/<id> links for one CompOSE family.

    Only the detail-page link is read. Density and particle columns in this
    payload are ignored.
    """
    start = 0
    page_size = 200
    ids: list[int] = []
    total = None
    while True:
        response = client.get(
            INDEX_URL,
            params={"fam": family, "start": start, "length": page_size},
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        rows = payload.get("data") or []
        if total is None:
            total = int(payload.get("recordsTotal") or 0)
        if not rows:
            break
        for row in rows:
            if COLD_NS_FAMILY not in row and family == 3:
                raise SystemExit(
                    "family index row is not labeled Cold Neutron Star EoS; "
                    "refusing to guess ids"
                )
            match = re.search(r'href="/eos/(\d+)"', str(row[-1]))
            if match is None:
                raise SystemExit(f"family index row has no /eos/<id> link: {row[-1]!r}")
            ids.append(int(match.group(1)))
        start += len(rows)
        if total is not None and start >= total:
            break
        if len(rows) < page_size:
            break
    unique = sorted(set(ids))
    if len(unique) != len(ids):
        raise SystemExit("family index repeated an EoS id")
    return unique


def fetch_html(client: requests.Session, url: str) -> tuple[int, str, str]:
    last_error = ""
    for attempt in range(4):
        try:
            response = client.get(url, timeout=45)
        except requests.RequestException as exc:
            last_error = str(exc)
            time.sleep(1.5 * (attempt + 1))
            continue
        if response.status_code in {429, 500, 502, 503, 504}:
            last_error = f"HTTP {response.status_code}"
            time.sleep(1.5 * (attempt + 1))
            continue
        response.encoding = response.encoding or "utf-8"
        return response.status_code, response.text, ""
    return 0, "", last_error or "request failed"


def fetch_one(
    client: requests.Session,
    limiter: RateLimiter,
    compose_id: int,
    cache_dir: Path | None,
    use_cache: bool,
    retrieved_utc: str,
) -> dict[str, str]:
    page_url = f"{BASE}/eos/{compose_id}"
    cache_path = None if cache_dir is None else cache_dir / f"{compose_id}.html"
    status = 0
    html = ""
    error = ""
    if use_cache and cache_path is not None and cache_path.is_file():
        html = cache_path.read_text(encoding="utf-8")
        status = 200
    else:
        limiter.wait()
        status, html, error = fetch_html(client, page_url)
        if status == 200 and cache_path is not None:
            cache_path.write_text(html, encoding="utf-8")
    if status == 200 and html:
        row = parse_eos_html(html, compose_id, page_url, retrieved_utc)
    else:
        row = {column: "" for column in COLUMNS}
        row["compose_id"] = str(compose_id)
        row["page_url"] = page_url
        row["retrieved_utc"] = retrieved_utc
        row["missing_fields"] = ", ".join(FIELD_LABELS.values())
        row["error"] = error or f"HTTP {status}"
    row["http_status"] = str(status)
    return row


def markdown_cell(value: str) -> str:
    value = value.replace("\\", "\\\\").replace("|", "\\|")
    return re.sub(r"\s+", " ", value).strip()


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(path: Path, rows: list[dict[str, str]], family: int, retrieved_utc: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = [
        "compose_id",
        "name",
        "particles",
        "nb_min",
        "nb_max",
        "abstract",
        "references",
    ]
    lines = [
        "# CompOSE HTML fields",
        "",
        f"Retrieved {retrieved_utc} from `https://compose.obspm.fr/eos/<id>`.",
        f"Ids are the detail links on family {family} ({COLD_NS_FAMILY}), "
        f"`{INDEX_URL}?fam={family}`.",
        "Particles, nb min, nb max, Abstract, and References are the text of those "
        "HTML fields. nb min and nb max are baryon density in fm^-3, copied as displayed.",
        "Reference links are the `href` on each citation under References, "
        "including Further references when that subsection is present. "
        "Those links are in `compose_html_fields.csv`.",
        "Family labels and the keep/drop split are in `compose_inclusion.md`.",
        "",
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows:
        cells = [markdown_cell(row[column]) for column in header]
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_id_list(raw: str) -> list[int]:
    ids = []
    for piece in raw.split(","):
        piece = piece.strip()
        if not piece:
            continue
        ids.append(int(piece))
    return ids


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fam", type=int, default=3, help="CompOSE family id (default: 3, cold neutron-star EoS)")
    parser.add_argument("--ids", default="", help="Comma-separated EoS ids. Skips the family index.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--md", type=Path, default=DEFAULT_MD)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--no-cache", action="store_true", help="Do not write the raw HTML pages")
    parser.add_argument("--refresh", action="store_true", help="Download again even if a cached page exists")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--delay", type=float, default=0.35, help="Minimum seconds between HTTP requests")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.workers < 1:
        raise SystemExit("--workers must be at least 1")

    retrieved_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    client = session()
    if args.ids:
        ids = parse_id_list(args.ids)
    else:
        ids = list_family_ids(client, args.fam)
    if not ids:
        raise SystemExit("no CompOSE ids to fetch")

    cache_dir = None if args.no_cache else args.cache_dir
    if cache_dir is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
    use_cache = not args.refresh
    limiter = RateLimiter(args.delay)

    rows: list[dict[str, str]] = []
    done = 0
    total = len(ids)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [
            pool.submit(
                fetch_one,
                client,
                limiter,
                compose_id,
                cache_dir,
                use_cache,
                retrieved_utc,
            )
            for compose_id in ids
        ]
        for future in as_completed(futures):
            rows.append(future.result())
            done += 1
            if done == total or done % 20 == 0:
                print(f"fetched {done}/{total}", file=sys.stderr)

    rows.sort(key=lambda row: int(row["compose_id"]))
    write_csv(args.csv, rows)
    write_markdown(args.md, rows, args.fam, retrieved_utc)

    failed = [row for row in rows if row["http_status"] != "200" or row["missing_fields"] or row["error"]]
    print(f"wrote {len(rows)} rows", file=sys.stderr)
    print(f"csv {args.csv}", file=sys.stderr)
    print(f"markdown {args.md}", file=sys.stderr)
    if failed:
        print(f"rows with http errors or missing fields: {len(failed)}", file=sys.stderr)
        for row in failed:
            print(
                f"  id {row['compose_id']}: status={row['http_status']} "
                f"missing={row['missing_fields'] or '-'} error={row['error'] or '-'}",
                file=sys.stderr,
            )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
