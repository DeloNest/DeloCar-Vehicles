#!/usr/bin/env python3
"""
Scans `cars/<brand>/<model>/*.webp` and generates `index.json` at the repo root.

Supported filenames inside `cars/<brand>/<model>/`:
  - `default.webp`         -> fallback image for any year of that model
  - `2008-2012.webp`       -> generation range (inclusive: 2008..2012)
  - `2009.webp`            -> single model year (2009..2009)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARS_DIR = ROOT / "cars"
INDEX_FILE = ROOT / "index.json"

RANGE_RE = re.compile(r"^(\d{4})-(\d{4})$")
YEAR_RE = re.compile(r"^(\d{4})$")


def build_index() -> dict:
    brands: dict[str, dict] = {}
    total_models = 0
    total_images = 0

    if not CARS_DIR.exists():
        return {"version": 1, "brands": {}, "count_models": 0, "count_images": 0}

    for brand_dir in sorted(p for p in CARS_DIR.iterdir() if p.is_dir()):
        brand_slug = brand_dir.name.lower()
        models_map: dict[str, dict] = {}

        for model_dir in sorted(p for p in brand_dir.iterdir() if p.is_dir()):
            model_slug = model_dir.name.lower()
            default_rel: str | None = None
            generations: list[dict] = []

            for img in sorted(model_dir.glob("*.webp")):
                rel = img.relative_to(ROOT).as_posix()
                stem = img.stem.lower()
                if stem == "default":
                    default_rel = rel
                    total_images += 1
                    continue

                m_range = RANGE_RE.match(stem)
                if m_range:
                    y_from, y_to = int(m_range.group(1)), int(m_range.group(2))
                    if y_from > y_to:
                        y_from, y_to = y_to, y_from
                    generations.append({"from": y_from, "to": y_to, "file": rel})
                    total_images += 1
                    continue

                m_year = YEAR_RE.match(stem)
                if m_year:
                    y = int(m_year.group(1))
                    generations.append({"from": y, "to": y, "file": rel})
                    total_images += 1

            generations.sort(key=lambda g: (g["from"], g["to"]))
            if default_rel or generations:
                entry: dict = {}
                if default_rel:
                    entry["default"] = default_rel
                if generations:
                    entry["generations"] = generations
                models_map[model_slug] = entry
                total_models += 1

        if models_map:
            brands[brand_slug] = models_map

    return {
        "version": 1,
        "base_cdn": "https://cdn.jsdelivr.net/gh/DeloNest/DeloCar-Vehicles@main/",
        "base_raw": "https://raw.githubusercontent.com/DeloNest/DeloCar-Vehicles/main/",
        "count_brands": len(brands),
        "count_models": total_models,
        "count_images": total_images,
        "brands": brands,
    }


def main() -> None:
    data = build_index()
    INDEX_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Generated {INDEX_FILE.name}: "
        f"{data['count_brands']} brands, {data['count_models']} models, {data['count_images']} images."
    )


if __name__ == "__main__":
    main()
