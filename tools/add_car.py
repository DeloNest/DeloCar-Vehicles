#!/usr/bin/env python3
"""
Add & standardize car images for DeloCar-Vehicles.

Turns any car photo into a clean, centered, transparent WebP (900x520) matching
the unified studio aesthetic, saves it under `cars/<brand>/<model>/<years>.webp`,
and rebuilds `index.json` automatically.

Examples:
  # 1. Single car (restyle real photo via Gemini AI + remove background):
  python tools/add_car.py inbox/accord2008.jpg --brand honda --model accord --years 2008-2012 --ai --remove-bg

  # 2. Single car (already clean photo, just remove background & convert to WebP):
  python tools/add_car.py inbox/camry.png --brand toyota --model camry --years 2018-2024 --remove-bg

  # 3. Batch mode: drop files named `<brand>__<model>__<years>.<ext>` in `inbox/` and run:
  python tools/add_car.py --batch --ai --remove-bg
"""

from __future__ import annotations

import argparse
import io
import os
import re
import sys
from pathlib import Path

from PIL import Image

import rebuild_index

ROOT = Path(__file__).resolve().parent.parent
CARS_DIR = ROOT / "cars"
INBOX_DIR = ROOT / "inbox"

CANVAS_W = 900
CANVAS_H = 520
PADDING_RATIO = 0.07

UNIFIED_STYLE_PROMPT = (
    "Transform this exact car model and generation into a clean automotive infotainment "
    "3D studio illustration: front three-quarter view facing left, smooth matte pearl-white body paint, "
    "realistic dark tinted windows and alloy wheels, soft even studio lighting with a subtle ground shadow "
    "under the tires, isolated on a completely pure solid white (#FFFFFF) background. "
    "Keep the exact headlights, grille, bumper, and body proportions of this specific car generation. "
    "No text, no badges or logos in the background, no reflections, no scenery."
)


def slugify(text: str) -> str:
    s = text.strip().lower().replace("_", "-").replace(" ", "-")
    s = re.sub(r"[^a-z0-9\-]", "", s)
    return re.sub(r"-+", "-", s).strip("-")


def restyle_with_gemini(image_bytes: bytes) -> bytes:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is required when using --ai")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    src_img = Image.open(io.BytesIO(image_bytes))
    resp = client.models.generate_content(
        model="gemini-2.5-flash-image-preview",
        contents=[UNIFIED_STYLE_PROMPT, src_img],
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
    )
    for part in resp.candidates[0].content.parts:
        if getattr(part, "inline_data", None) and part.inline_data.data:
            return part.inline_data.data
    raise RuntimeError("Gemini did not return an image part")


def remove_background(image_bytes: bytes) -> Image.Image:
    try:
        from rembg import remove  # type: ignore

        out_bytes = remove(image_bytes)
        return Image.open(io.BytesIO(out_bytes)).convert("RGBA")
    except ImportError:
        print("  [info] `rembg` not installed; using fast white-background alpha key (pip install rembg for best edges).")
        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        pixels = img.load()
        w, h = img.size
        for y in range(h):
            for x in range(w):
                r, g, b, a = pixels[x, y]
                if r > 242 and g > 242 and b > 242:
                    pixels[x, y] = (r, g, b, 0)
        return img


def normalize_canvas(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    max_w = int(CANVAS_W * (1 - 2 * PADDING_RATIO))
    max_h = int(CANVAS_H * (1 - 2 * PADDING_RATIO))
    scale = min(max_w / img.width, max_h / img.height)
    new_w = max(1, int(img.width * scale))
    new_h = max(1, int(img.height * scale))
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    offset_x = (CANVAS_W - new_w) // 2
    offset_y = (CANVAS_H - new_h) // 2
    canvas.paste(resized, (offset_x, offset_y), resized)
    return canvas


def process_one(src: Path, brand: str, model: str, years: str, use_ai: bool, strip_bg: bool) -> Path:
    brand_slug = slugify(brand)
    model_slug = slugify(model)
    stem = "default" if years.strip().lower() in ("", "default") else years.strip().lower()
    if stem != "default" and not re.match(r"^\d{4}(-\d{4})?$", stem):
        raise ValueError(f"Invalid --years value '{years}'. Use 'default', '2009', or '2008-2012'.")

    print(f"Processing {src.name} -> cars/{brand_slug}/{model_slug}/{stem}.webp")
    raw = src.read_bytes()
    if use_ai:
        print("  -> Restyling via Gemini AI...")
        raw = restyle_with_gemini(raw)
    img = remove_background(raw) if strip_bg else Image.open(io.BytesIO(raw)).convert("RGBA")
    final_img = normalize_canvas(img)

    out_dir = CARS_DIR / brand_slug / model_slug
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{stem}.webp"
    final_img.save(out_file, format="WEBP", quality=88, method=6)
    kb = out_file.stat().st_size / 1024
    print(f"  -> Saved {out_file.relative_to(ROOT)} ({kb:.1f} KB)")
    return out_file


def run_batch(use_ai: bool, strip_bg: bool) -> None:
    if not INBOX_DIR.exists():
        print("No inbox/ folder found.")
        return
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    files = [p for p in sorted(INBOX_DIR.iterdir()) if p.is_file() and p.suffix.lower() in exts]
    if not files:
        print("inbox/ is empty. Drop files named `<brand>__<model>__<years>.jpg` (e.g. honda__accord__2008-2012.jpg).")
        return

    processed = 0
    for f in files:
        parts = f.stem.split("__")
        if len(parts) < 2:
            print(f"  [skip] {f.name} — expected `<brand>__<model>__<years>.<ext>`")
            continue
        brand = parts[0]
        model = parts[1]
        years = parts[2] if len(parts) >= 3 else "default"
        process_one(f, brand, model, years, use_ai=use_ai, strip_bg=strip_bg)
        processed += 1

    if processed:
        rebuild_index.main()


def main() -> None:
    parser = argparse.ArgumentParser(description="Add standardized car images to DeloCar-Vehicles")
    parser.add_argument("image", nargs="?", help="Path to source image")
    parser.add_argument("--brand", help="Brand slug (e.g. honda, toyota)")
    parser.add_argument("--model", help="Model slug (e.g. accord, land-cruiser)")
    parser.add_argument("--years", default="default", help="Generation range (e.g. 2008-2012) or 'default'")
    parser.add_argument("--ai", action="store_true", help="Restyle real photo to unified white 3/4 studio style via Gemini API")
    parser.add_argument("--remove-bg", action="store_true", help="Strip background to transparent PNG/WebP")
    parser.add_argument("--batch", action="store_true", help="Process all `<brand>__<model>__<years>.*` files in inbox/")
    args = parser.parse_args()

    if args.batch:
        run_batch(use_ai=args.ai, strip_bg=args.remove_bg)
        return

    if not args.image or not args.brand or not args.model:
        parser.error("Provide `image --brand <brand> --model <model>` or use `--batch`.")

    process_one(Path(args.image), args.brand, args.model, args.years, use_ai=args.ai, strip_bg=args.remove_bg)
    rebuild_index.main()


if __name__ == "__main__":
    main()
