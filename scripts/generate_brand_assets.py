#!/usr/bin/env python3
"""
Generate BOCHUANG (Jieyang Bochuang Hardware Products Co., Ltd.) dual-contrast SVG/PNG brand assets,
favicons, site.webmanifest, and real-photo composite category banners strictly from localized
ZH_COUNT == 0 product photos in site/images/products/. Never overwrites site/images/products/*.jpg.
"""
import json
import os
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(os.environ.get("BOCHUANG_ROOT", str(Path(__file__).resolve().parent.parent))).resolve()
SITE_DIR = ROOT / "site"
IMG_DIR = SITE_DIR / "images"
PROD_DIR = IMG_DIR / "products"
CAT_DIR = IMG_DIR / "categories"
CURATED_PATH = ROOT / "raw_crawl" / "curated_catalog.json"

PROD_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Dual-Contrast Vector SVG Logos
svg_logo = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 64" width="320" height="64" role="img" aria-label="BOCHUANG Cutlery & Tableware Logo">
  <rect x="4" y="6" width="52" height="52" rx="12" fill="#0F172A"/>
  <path d="M18 44 L38 20 M38 20 L42 24 L22 48 Z" fill="#D97706"/>
  <path d="M26 18 C26 18, 30 22, 34 26 L31 29 L23 21 Z" fill="#F59E0B"/>
  <path d="M42 44 L22 20 M20 22 L24 18 L44 42 Z" fill="#D97706"/>
  <circle cx="30" cy="32" r="3.5" fill="#FAF9F5"/>
  <text x="68" y="34" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Arial, sans-serif" font-weight="900" font-size="23" letter-spacing="2" fill="#0F172A">BOCHUANG</text>
  <text x="69" y="50" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Arial, sans-serif" font-weight="700" font-size="9.5" letter-spacing="1.4" fill="#D97706">JIEYANG · CUTLERY &amp; FLATWARE</text>
</svg>
'''
(IMG_DIR / "logo.svg").write_text(svg_logo, encoding="utf-8")

svg_logo_light = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 64" width="320" height="64" role="img" aria-label="BOCHUANG Cutlery & Tableware Logo Light">
  <rect x="4" y="6" width="52" height="52" rx="12" fill="#D97706"/>
  <path d="M18 44 L38 20 M38 20 L42 24 L22 48 Z" fill="#FAF9F5"/>
  <path d="M26 18 C26 18, 30 22, 34 26 L31 29 L23 21 Z" fill="#FEF3C7"/>
  <path d="M42 44 L22 20 M20 22 L24 18 L44 42 Z" fill="#FAF9F5"/>
  <circle cx="30" cy="32" r="3.5" fill="#0F172A"/>
  <text x="68" y="34" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Arial, sans-serif" font-weight="900" font-size="23" letter-spacing="2" fill="#FAF9F5">BOCHUANG</text>
  <text x="69" y="50" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Arial, sans-serif" font-weight="700" font-size="9.5" letter-spacing="1.4" fill="#FCD34D">JIEYANG · CUTLERY &amp; FLATWARE</text>
</svg>
'''
(IMG_DIR / "logo-light.svg").write_text(svg_logo_light, encoding="utf-8")

svg_favicon = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <rect x="2" y="2" width="60" height="60" rx="14" fill="#0F172A"/>
  <path d="M16 48 L48 16 M48 16 L52 20 L20 52 Z" fill="#D97706"/>
  <path d="M48 48 L16 16 M14 18 L18 14 L50 46 Z" fill="#F59E0B"/>
  <circle cx="32" cy="32" r="5" fill="#FAF9F5"/>
</svg>
'''
(IMG_DIR / "favicon.svg").write_text(svg_favicon, encoding="utf-8")
(SITE_DIR / "favicon.svg").write_text(svg_favicon, encoding="utf-8")


def make_favicon_png(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (15, 23, 42, 255))
    draw = ImageDraw.Draw(img)
    pad = size // 5
    draw.line([(pad, size - pad), (size - pad, pad)], fill=(217, 119, 6), width=max(2, size // 12))
    draw.line([(pad, pad), (size - pad, size - pad)], fill=(245, 158, 11), width=max(2, size // 12))
    r = max(2, size // 10)
    draw.ellipse([(size // 2 - r, size // 2 - r), (size // 2 + r, size // 2 + r)], fill=(250, 249, 245))
    return img


for sz in [16, 32, 48, 180, 192, 512]:
    icon = make_favicon_png(sz)
    icon.save(SITE_DIR / f"favicon-{sz}x{sz}.png")
    if sz == 32:
        icon.save(SITE_DIR / "favicon.ico")
        icon.save(SITE_DIR / "favicon.png")
    if sz == 180:
        icon.save(SITE_DIR / "apple-touch-icon.png")

manifest = {
    "name": "BOCHUANG Stainless Steel Cutlery & Tableware",
    "short_name": "BOCHUANG Cutlery",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#0F172A",
    "theme_color": "#D97706",
    "icons": [
        {"src": "/favicon-192x192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "/favicon-512x512.png", "sizes": "512x512", "type": "image/png"},
    ],
}
(SITE_DIR / "site.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

# 2. Build Real-Photo Composite Category Banners from actual localized product photos
if CURATED_PATH.exists():
    prods = json.loads(CURATED_PATH.read_text(encoding="utf-8"))
    by_cat = defaultdict(list)
    for p in prods:
        img_path = SITE_DIR / p["image"].lstrip("/")
        if img_path.exists():
            by_cat[p["category"]].append(img_path)

    for cat_id, img_paths in by_cat.items():
        banner = Image.new("RGB", (1200, 630), (15, 23, 42))
        draw = ImageDraw.Draw(banner)
        draw.rectangle([(0, 616), (1200, 630)], fill=(217, 119, 6))

        # Place 4 real product photos on the right mosaic grid (560x560 area)
        tiles = img_paths[:4]
        positions = [(630, 35), (910, 35), (630, 315), (910, 315)]
        for idx, tile_path in enumerate(tiles):
            try:
                tile = Image.open(tile_path).convert("RGB").resize((260, 260), Image.Resampling.LANCZOS)
                banner.paste(tile, positions[idx])
            except Exception:
                pass

        cat_name = next((p["category_name"] for p in prods if p["category"] == cat_id), cat_id)
        draw.rectangle([(60, 120), (68, 175)], fill=(217, 119, 6))
        draw.text((84, 125), "BOCHUANG CUTLERY · JIEYANG OEM FACTORY", fill=(245, 158, 11))
        draw.text((60, 210), cat_name[:38], fill=(255, 255, 255))
        draw.text((60, 280), f"{len(img_paths)} Verified Export Models · Real Factory Catalog", fill=(203, 213, 225))
        draw.text((60, 350), "• Food-Grade SUS 304 / 410 / 420 / Pure Titanium / PLA", fill=(226, 232, 240))
        draw.text((60, 390), "• FDA 21 CFR 175.300 & EU LFGB § 30/31 Certified", fill=(226, 232, 240))
        draw.text((60, 430), "• FOB Shantou / Shenzhen Port · cutleryoem.com", fill=(226, 232, 240))
        banner.save(CAT_DIR / f"{cat_id}.jpg", quality=92)
    print(f"Generated {len(by_cat)} real-photo composite category banners in site/images/categories/.")
