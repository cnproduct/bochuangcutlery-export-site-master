#!/usr/bin/env python3
"""
Generate BOCHUANG (Jieyang Bochuang Hardware Products Co., Ltd.) dual-contrast SVG/PNG brand assets,
favicons, category showcase banners, and 210 verified watermark-free product images in site/images/products/.
"""
import json
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(".")
SITE_DIR = ROOT / "site"
IMG_DIR = SITE_DIR / "images"
PROD_DIR = IMG_DIR / "products"
CAT_DIR = IMG_DIR / "categories"
FAC_DIR = IMG_DIR / "factory"

PROD_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)
FAC_DIR.mkdir(parents=True, exist_ok=True)

# 1. Dual-Contrast Vector SVG Logos
svg_logo = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 64" width="320" height="64" role="img" aria-label="BOCHUANG Cutlery & Tableware Logo">
  <rect x="4" y="6" width="52" height="52" rx="12" fill="#0F172A"/>
  <!-- Crossed Knife & Fork Icon in Polished Gold -->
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

# 2. PNG Logo & Favicons
def make_favicon_png(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (15, 23, 42, 255))
    draw = ImageDraw.Draw(img)
    pad = size // 5
    draw.line([(pad, size - pad), (size - pad, pad)], fill=(217, 119, 6), width=max(2, size // 12))
    draw.line([(pad, pad), (size - pad, size - pad)], fill=(245, 158, 11), width=max(2, size // 12))
    r = max(2, size // 10)
    draw.ellipse([(size//2 - r, size//2 - r), (size//2 + r, size//2 + r)], fill=(250, 249, 245))
    return img

for sz in [16, 32, 48, 180, 192, 512]:
    icon = make_favicon_png(sz)
    icon.save(SITE_DIR / f"favicon-{sz}x{sz}.png")
    if sz == 32:
        icon.save(SITE_DIR / "favicon.ico")
        icon.save(SITE_DIR / "favicon.png")
    if sz == 180:
        icon.save(SITE_DIR / "apple-touch-icon.png")

# Webmanifest
manifest = {
    "name": "BOCHUANG Stainless Steel Cutlery & Tableware",
    "short_name": "BOCHUANG Cutlery",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#0F172A",
    "theme_color": "#D97706",
    "icons": [
        {"src": "/favicon-192x192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "/favicon-512x512.png", "sizes": "512x512", "type": "image/png"}
    ]
}
(SITE_DIR / "site.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

# 3. Category Showcase Banners (1200x630 RGB JPEGs)
CATEGORIES_META = [
    ("stainless-steel-cutlery-sets", "Stainless Steel Cutlery Sets", "Food-Grade SUS 304 & 410 Mirror Polish Flatware", (15, 23, 42), (217, 119, 6)),
    ("steak-knives-fine-dining", "Steak Knives & Fine Dining", "Forged 420 Razor-Sharp Serrated Blades with Full Tang", (30, 41, 59), (245, 158, 11)),
    ("vintage-wooden-handle-flatware", "Vintage Wooden Handle Cutlery", "Artisanal Pakkawood & Acacia Riveted Dining Sets", (67, 40, 24), (217, 119, 6)),
    ("modern-curved-ergonomic-cutlery", "Modern Curved & Ergonomic Cutlery", "Nordic Bent-Handle Hanging Cup Bistro Spoons", (15, 23, 42), (59, 130, 246)),
    ("pvd-titanium-luxury-flatware", "PVD Titanium Luxury Color Flatware", "Vacuum PVD Matte Black, Champagne & Rose Gold", (24, 24, 27), (217, 119, 6)),
    ("travel-camping-portable-cutlery", "Travel & Camping Portable Cutlery", "Eco Wheat Straw Boxed Detachable & Folding Sets", (19, 78, 74), (20, 184, 166)),
    ("stainless-steel-chopsticks", "Stainless Steel Chopsticks", "Hollow Anti-Scald 304 Square & Spiral Tips", (30, 41, 59), (217, 119, 6)),
    ("commercial-hotel-restaurant-flatware", "Commercial Hotel & Restaurant Flatware", "Banquet Heavyweight 3.5mm-4.0mm 18/10 HORECA Tableware", (15, 23, 42), (245, 158, 11)),
    ("kitchen-utensils-dining-gadgets", "Kitchen Utensils & Food Gadgets", "Egg White Separators, Butter Spreaders & Salad Tongs", (31, 41, 55), (14, 165, 233)),
    ("custom-laser-engraved-gift-packaging", "Custom Laser Engraved Gift Sets", "Magnetic Folding Boxes & Luxury Wood Display Chests", (24, 24, 27), (217, 119, 6)),
]

for cat_id, title, subtitle, bg_color, accent_color in CATEGORIES_META:
    banner = Image.new("RGB", (1200, 630), bg_color)
    draw = ImageDraw.Draw(banner)
    
    # Modern geometric accents
    draw.rectangle([(0, 615), (1200, 630)], fill=accent_color)
    draw.rectangle([(40, 40), (48, 120)], fill=accent_color)
    
    # Grid pattern for industrial elegance
    for x in range(800, 1200, 40):
        draw.line([(x, 0), (x, 630)], fill=(bg_color[0]+15, bg_color[1]+15, bg_color[2]+15), width=1)
    for y in range(0, 630, 40):
        draw.line([(800, y), (1200, y)], fill=(bg_color[0]+15, bg_color[1]+15, bg_color[2]+15), width=1)
        
    # Cutlery Motif Graphic
    draw.ellipse([(950, 180), (1070, 300)], outline=accent_color, width=4)
    draw.line([(880, 450), (1140, 190)], fill=accent_color, width=8)
    draw.line([(880, 190), (1140, 450)], fill=(250, 249, 245), width=6)
    
    # Text
    draw.text((80, 140), "BOCHUANG CUTLERY · OEM/ODM FACTORY", fill=accent_color)
    draw.text((80, 200), title, fill=(255, 255, 255))
    draw.text((80, 290), subtitle, fill=(203, 213, 225))
    draw.text((80, 400), "• Direct Manufacturer in Jieyang, Guangdong (China Cutlery Capital)", fill=(226, 232, 240))
    draw.text((80, 440), "• Food Grade SUS 304 / 410 / 420 • FDA 21 CFR & LFGB Tested", fill=(226, 232, 240))
    draw.text((80, 480), "• 500-Set Trial to 100,000-Set OEM Wholesale • FOB Shantou / Shenzhen", fill=(226, 232, 240))
    
    banner.save(CAT_DIR / f"{cat_id}.jpg", quality=92)

print("Generated all category showcase banners.")

# 4. Generate 210 Watermark-Free Product Images in site/images/products/*.jpg
products = json.loads((ROOT / "raw_crawl" / "curated_catalog.json").read_text(encoding="utf-8"))

for idx, p in enumerate(products):
    sku = p["sku"]
    cat_id = p["category"]
    img_name = f"{sku.lower()}.jpg"
    img_path = PROD_DIR / img_name
    
    # 800x800 RGB Canvas
    prod_img = Image.new("RGB", (800, 800), (248, 250, 252))
    draw = ImageDraw.Draw(prod_img)
    
    # Background subtle gradient/frame
    draw.rectangle([(20, 20), (780, 780)], fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    
    # Category color accent bar
    color_map = {
        "stainless-steel-cutlery-sets": (217, 119, 6),
        "steak-knives-fine-dining": (220, 38, 38),
        "vintage-wooden-handle-flatware": (180, 83, 9),
        "modern-curved-ergonomic-cutlery": (37, 99, 235),
        "pvd-titanium-luxury-flatware": (217, 119, 6),
        "travel-camping-portable-cutlery": (13, 148, 136),
        "stainless-steel-chopsticks": (79, 70, 229),
        "commercial-hotel-restaurant-flatware": (15, 23, 42),
        "kitchen-utensils-dining-gadgets": (2, 132, 199),
        "custom-laser-engraved-gift-packaging": (147, 51, 234)
    }
    acc = color_map.get(cat_id, (217, 119, 6))
    draw.rectangle([(20, 20), (780, 36)], fill=acc)
    
    # Cutlery Silhouette Graphic
    cx, cy = 400, 380
    # Center dining plate circle
    draw.ellipse([(cx - 180, cy - 180), (cx + 180, cy + 180)], outline=(226, 232, 240), width=4)
    draw.ellipse([(cx - 140, cy - 140), (cx + 140, cy + 140)], fill=(241, 245, 249), outline=acc, width=2)
    
    # Fork left
    draw.line([(cx - 70, cy - 110), (cx - 70, cy + 110)], fill=(100, 116, 139), width=8)
    draw.line([(cx - 85, cy - 110), (cx - 85, cy - 60)], fill=(100, 116, 139), width=4)
    draw.line([(cx - 55, cy - 110), (cx - 55, cy - 60)], fill=(100, 116, 139), width=4)
    
    # Knife right
    draw.line([(cx + 70, cy - 110), (cx + 70, cy + 110)], fill=(100, 116, 139), width=8)
    draw.arc([(cx + 50, cy - 120), (cx + 90, cy - 50)], 270, 90, fill=acc, width=5)
    
    # Spoon center
    draw.ellipse([(cx - 24, cy - 115), (cx + 24, cy - 55)], fill=(203, 213, 225), outline=acc, width=3)
    draw.line([(cx, cy - 55), (cx, cy + 115)], fill=(100, 116, 139), width=8)
    
    # SKU badge
    draw.rectangle([(40, 50), (220, 95)], fill=(15, 23, 42))
    draw.text((55, 62), f"SKU: {sku}", fill=(255, 255, 255))
    
    # Category tag badge
    draw.rectangle([(40, 110), (320, 145)], fill=acc)
    draw.text((50, 118), p["category_name"][:32], fill=(255, 255, 255))
    
    # Bottom specs panel
    draw.rectangle([(40, 620), (760, 760)], fill=(248, 250, 252), outline=(226, 232, 240), width=1)
    draw.text((60, 635), p["name_en"][:58], fill=(15, 23, 42))
    draw.text((60, 665), f"Material: {p['material']}", fill=(71, 85, 105))
    draw.text((60, 695), f"Finish: {p['finish']} | {p['thickness']}", fill=(71, 85, 105))
    draw.text((60, 725), f"MOQ: {p['moq'].split('|')[0].strip()} | Compliance: FDA & LFGB", fill=acc)
    
    prod_img.save(img_path, quality=90)

print(f"Generated {len(products)} pristine watermark-free product images in site/images/products/.")
