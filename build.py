"""Build one news.json per add-on from the shared sources. No third-party packages.

    python build.py            # writes site/<addon>/news.json, fails on bad data
    python build.py --check    # checks only, writes nothing

Sources (edit these, never site/):
    src/latest/<addon>.json   that add-on's newest version and What's New
    src/products.json         every add-on's name, Superhive link and short description
    src/sales.json            sales, shared by every add-on

Each add-on reads https://andrewluzhets.github.io/addon-news/<addon>/news.json.
The checks mirror what the add-ons accept (connect_kit/core/help_news.py
read_news): an entry the add-on would drop is an error here instead.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
SITE = ROOT / "site"
STORE = "https://superhivemarket.com/"
VERSION = re.compile(r"^\d+(\.\d+){1,3}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load(path: pathlib.Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check(errors: list, ok: bool, msg: str) -> None:
    if not ok:
        errors.append(msg)


def build(write: bool) -> int:
    errors: list[str] = []
    products = load(SRC / "products.json")
    sales = load(SRC / "sales.json")
    check(errors, isinstance(products, dict), "products.json must be an object")
    check(errors, isinstance(sales, list), "sales.json must be a list")

    for key, p in products.items():
        check(errors, isinstance(p, dict) and p.get("name"), f"product {key}: needs a name")
        check(errors, str(p.get("url", "")).startswith(STORE), f"product {key}: url must be on {STORE}")

    ids = set()
    for i, s in enumerate(sales):
        tag = f"sale #{i + 1} ({s.get('id', '?')})"
        check(errors, bool(s.get("id")), f"{tag}: needs an id (used by Hide)")
        check(errors, s.get("id") not in ids, f"{tag}: id used twice")
        ids.add(s.get("id"))
        check(errors, bool(s.get("text")), f"{tag}: needs text, e.g. 'OpenSet Connect 30% Off'")
        check(errors, str(s.get("url", "")).startswith(STORE), f"{tag}: url must be on {STORE}")
        check(errors, DATE.match(str(s.get("end", ""))) is not None, f"{tag}: needs an end date YYYY-MM-DD")
        if s.get("start"):
            check(errors, DATE.match(str(s["start"])) is not None and str(s["start"]) <= str(s.get("end", "")),
                  f"{tag}: start must be YYYY-MM-DD and not after end")
        check(errors, isinstance(s.get("modules"), list) and s["modules"],
              f"{tag}: needs modules, the add-on ids it sells (hidden where installed)")
        if s.get("product"):
            check(errors, s["product"] in products, f"{tag}: product '{s['product']}' not in products.json")

    addons = sorted((SRC / "latest").glob("*.json"))
    check(errors, bool(addons), "src/latest has no add-ons")
    out = {}
    for path in addons:
        latest = load(path)
        check(errors, VERSION.match(str(latest.get("version", ""))) is not None,
              f"{path.name}: version must look like 1.2.0")
        check(errors, str(latest.get("notes_url", "")).startswith(STORE),
              f"{path.name}: notes_url must be on {STORE}")
        out[path.stem] = {"schema": 1, "latest": latest, "products": products, "sales": sales}

    if errors:
        print("NEWS BUILD FAILED:")
        for e in errors:
            print("  -", e)
        return 1
    today = datetime.date.today().isoformat()
    live = [s["id"] for s in sales if str(s["end"]) >= today]
    if write:
        for name, data in out.items():
            target = SITE / name / "news.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (SITE / "index.html").write_text(
            "<!doctype html><meta charset=utf-8><title>Add-on news</title>"
            "<p>News files for Andrew Luzhetskyi's Blender add-ons.</p>\n", encoding="utf-8")
    print(f"OK: {len(out)} add-ons ({', '.join(out)}), {len(sales)} sales ({len(live)} not ended)")
    return 0


if __name__ == "__main__":
    sys.exit(build(write="--check" not in sys.argv))
