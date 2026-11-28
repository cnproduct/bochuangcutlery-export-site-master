#!/usr/bin/env python3
"""
Idempotently merge real bamboo & wooden cutlery/tableware offers from
raw_crawl/source_feed_d_offers.json into raw_crawl/curated_catalog.json
under category `bamboo-wooden-cutlery-sets` (BC-BW-001..BC-BW-NNN),
without overwriting existing 792 localized product images.
"""
import concurrent.futures
import io
import json
import os
import re
import ssl
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(os.environ.get("BOCHUANG_ROOT", str(Path(__file__).resolve().parent.parent))).resolve()
RAW_BAMBOO = ROOT / "raw_crawl" / "source_feed_d_offers.json"
CURATED_PATH = ROOT / "raw_crawl" / "curated_catalog.json"
OUT_AUDIT = ROOT / "raw_crawl" / "title-fusion-audit.json"
TEMPLATES = ROOT / "templates"
PROD_IMG_DIR = ROOT / "site" / "images" / "products"
PROD_IMG_DIR.mkdir(parents=True, exist_ok=True)
NOW_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

LEAK_PATTERNS = [
    r"Source City?源头竹木餐具厂制品有限公司", r"源头竹木餐具厂", r"源头竹木餐具厂", r"Source City?", r"浙江",
    r"1688", r"阿里巴巴", r"亚马逊", r"虾皮", r"淘宝", r"拼多多",
    r"本店收藏排行第\d+名", r"\d+人评价\"[^\"]*\"", r"48小时发货", r"混批",
    r"一件代发", r"包邮", r"新人价", r"严选", r"厂家直销", r"现货批发",
]

CAT_ID = "bamboo-wooden-cutlery-sets"
CAT_NAME = "Bamboo & Wooden Cutlery & Spoons"
MAT = "100% Natural Moso Bamboo / FSC Acacia & Beechwood (Food-Safe Wax Finish)"
FINISH = "Smooth Sanded Natural Wood Grain / Compostable Raw Finish"
THICKNESS = "1.8 mm – 3.0 mm Ergonomic Carved / Molded Profile"
MOQ = "Trial: 500 pcs | OEM Laser Logo & Kraft Pack: 2,000 pcs"
TRENDS_KW = "bamboo cutlery manufacturer, wooden spoon wholesale OEM, disposable bamboo knife fork spoon, acacia wood honey spoon factory, eco wooden tableware"

HOOKS = [
    "Natural Bamboo Honey & Tea Measuring Spoon",
    "Eco-Friendly Disposable Bamboo Knife Fork Spoon Set",
    "Artisanal Acacia Wood Coffee & Dessert Spoon",
    "Japanese-Style Mini Bamboo Spice & Jam Scoop",
    "Compostable Bamboo Cocktail Pick & Fruit Fork",
    "Handcrafted Wooden Baby Feeding & Soup Spoon",
    "Custom Laser-Engraved Bamboo Cutlery Travel Kit",
]

PREFIXES = ["OEM Custom", "Wholesale", "Factory Direct", "Private Label", "Eco-Friendly", "Bulk Export"]
SUFFIXES = ["FDA & LFGB Certified", "Custom Logo OEM", "100% Compostable", "FOB China Wholesale", "Smooth Burr-Free"]

FEAT_MAP = [
    ("蜂蜜", "Honey Dipper & Jar"),
    ("咖啡", "Coffee & Espresso"),
    ("果酱", "Jam & Condiment"),
    ("宝宝", "Baby Safe Rounded"),
    ("儿童", "Kids Dining"),
    ("相思木", "Acacia Hardwood"),
    ("木勺", "Natural Hardwood"),
    ("竹勺", "Natural Moso Bamboo"),
    ("竹刀", "Bamboo Table Knife"),
    ("竹叉", "Bamboo Tasting Fork"),
    ("竹签", "Bamboo Skewer & Pick"),
    ("竹盘", "Bamboo Serving Tray"),
    ("筷", "Bamboo Chopsticks"),
    ("茶叶", "Tea Scoop"),
    ("调料", "Spice & Salt Scoop"),
    ("冰淇淋", "Ice Cream & Gelato"),
    ("套装", "Multi-Piece Set"),
    ("logo", "Custom Laser Logo"),
]


def clean_zh(text: str) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    for pat in LEAK_PATTERNS:
        t = re.sub(pat, "", t, flags=re.I)
    t = re.sub(r"\s{2,}", " ", t).strip(" -/|,，。\"")
    return t or "天然竹木餐具"


def is_valid_bamboo_tableware(title: str) -> bool:
    t = (title or "").strip()
    if len(t) < 4:
        return False
    if re.search(r"(牙刷|toothbrush|补差价|运费链接|专拍链接|邮费)", t, re.I):
        return False
    return True


def normalize_img_url(url: str) -> str:
    u = (url or "").strip()
    if u.startswith("//"):
        u = "https:" + u
    u = re.sub(r"([._])\d+x\d+[^.]*\.(jpg|jpeg|png|webp)$", r".\2", u, flags=re.I)
    u = re.sub(r"\.webp$", "", u, flags=re.I)
    return u


def download_job(job):
    url, dst = job
    ctx = ssl._create_unverified_context()
    candidates = [normalize_img_url(url)]
    if url and normalize_img_url(url) != url:
        candidates.append(url if not url.startswith("//") else "https:" + url)
    for cand in candidates:
        if not cand:
            continue
        try:
            req = urllib.request.Request(
                cand,
                headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", "Referer": "https://www.1688.com/"},
            )
            with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
                raw = resp.read()
            if len(raw) < 2000:
                continue
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            im.thumbnail((800, 800), Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", (800, 800), (255, 255, 255))
            canvas.paste(im, ((800 - im.width) // 2, (800 - im.height) // 2))
            canvas.save(dst, "JPEG", quality=92, optimize=True)
            return True
        except Exception:
            continue
    return False


def slugify(text: str) -> str:
    return re.sub(r"-{2,}", "-", re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-"))[:52].strip("-")


def trim_at_word(text: str, max_len: int) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    if len(t) <= max_len:
        return t
    cut = t[: max_len - 1].rsplit(" ", 1)[0].rstrip(",;:-·—")
    return cut if len(cut) >= max_len // 2 else t[: max_len - 1]


def main():
    existing = json.loads(CURATED_PATH.read_text(encoding="utf-8"))
    base_products = [p for p in existing if p.get("source_store") != "source_feed_d"]
    # Clean any old bc-bw-*.jpg before re-downloading bamboo batch
    for old_bw in PROD_IMG_DIR.glob("bc-bw-*.jpg"):
        old_bw.unlink()

    seen_imgs = {p.get("source_image_url", "") for p in base_products}
    used_titles = {p["name_en"].lower() for p in base_products}
    used_slugs = {p["slug"] for p in base_products}

    raw_bamboo = json.loads(RAW_BAMBOO.read_text(encoding="utf-8"))
    items = raw_bamboo.get("items", [])

    drafts = []
    dl_jobs = []
    skipped = Counter()
    num = 0

    for it in items:
        raw_t = it.get("title_zh", "")
        if not is_valid_bamboo_tableware(raw_t):
            skipped["non_tableware_filtered"] += 1
            continue
        norm_img = normalize_img_url(it.get("image_url", ""))
        if not norm_img or norm_img in seen_imgs:
            skipped["duplicate_or_missing_img"] += 1
            continue
        seen_imgs.add(norm_img)

        num += 1
        sku = f"BC-BW-{num:03d}"
        cleaned_zh = clean_zh(raw_t)
        t_low = cleaned_zh.lower()

        hook = HOOKS[(num - 1) % len(HOOKS)]
        pref = PREFIXES[(num + len(drafts)) % len(PREFIXES)]
        suff = SUFFIXES[(num * 2 + len(drafts)) % len(SUFFIXES)]
        feats = [en for zh, en in FEAT_MAP if zh in t_low]
        feat_str = " · ".join(dict.fromkeys(feats[:2])) if feats else "100% Compostable Craft"

        cand = f"{pref} {hook} — {feat_str}"
        if cand.lower() in used_titles:
            cand = f"{pref} {hook} — {feat_str} ({suff})"
        if cand.lower() in used_titles:
            cand = f"{pref} {hook} — {feat_str} Model {num:03d}"
        used_titles.add(cand.lower())

        base_slug = slugify(f"{hook} {feats[0] if feats else 'bamboo wood'}")
        slug = f"{base_slug}-{sku.lower()}"
        if slug in used_slugs:
            slug = f"{base_slug}-{num:03d}-{sku.lower()}"
        used_slugs.add(slug)

        short_title = trim_at_word(f"{pref} {hook}", 44)
        seo_title = f"{short_title} ({sku}) | BOCHUANG"
        meta_kw = f"{TRENDS_KW}, {', '.join(dict.fromkeys(feats[:3])).lower() if feats else 'bamboo spoon cutlery'}, cutleryoem"
        meta_desc = trim_at_word(
            f"Source {pref.lower()} {hook.lower()} ({sku}) wholesale by BOCHUANG OEM factory: {MAT}, {FINISH}. {MOQ.split('|')[0].strip()}.",
            158,
        )

        img_fname = f"{sku.lower()}.jpg"
        dl_jobs.append((it.get("image_url", ""), PROD_IMG_DIR / img_fname))

        drafts.append({
            "sku": sku,
            "slug": slug,
            "offer_id": str(it.get("offerId", "")),
            "source_store": "source_feed_d",
            "name": f"{cand} [{sku}]",
            "name_en": cand,
            "name_zh": cleaned_zh,
            "seo_title": seo_title,
            "meta_keywords": meta_kw,
            "meta_description": meta_desc,
            "category": CAT_ID,
            "category_name": CAT_NAME,
            "material": MAT,
            "finish": FINISH,
            "dimensions": "Standard Export Bamboo & Hardwood Sizing (Custom Laser Sizing Available)",
            "thickness": THICKNESS,
            "moq": MOQ,
            "price_rmb": (it.get("price_rmb") or "").strip() or "0.60",
            "sales_1688": clean_zh(it.get("sales_text") or ""),
            "lead_time": "3-5 days samples, 15-22 days mass production FOB China",
            "compliance": "FDA 21 CFR 176.170, EU LFGB Wood Contact Safe, FSC Sourcing, 100% Compostable",
            "image": f"/images/products/{img_fname}",
            "source_image_url": norm_img,
            "specs": {
                "Material Grade": MAT,
                "Surface Finish": FINISH,
                "Thickness / Profile": THICKNESS,
                "Compostability": "100% Biodegradable Natural Bamboo & Wood",
                "Testing Compliance": "FDA 21 CFR, EU LFGB, FSC Chain Ready",
                "Packaging Options": "Bulk Kraft Carton / Custom Paper Sleeve / Laser Engraved Set",
            },
        })

    print(f"Downloading {len(dl_jobs)} new bamboo/wooden cutlery images...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        res = list(ex.map(download_job, dl_jobs))

    added = [p for p, ok in zip(drafts, res) if ok]
    merged = base_products + added
    CURATED_PATH.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    audit_rows = [
        {
            "sku": p["sku"],
            "slug": p["slug"],
            "category": p["category"],
            "raw_title_zh": p["name_zh"],
            "seo_title": p["seo_title"],
            "meta_keywords": p["meta_keywords"],
            "meta_description": p["meta_description"],
        }
        for p in merged
    ]
    OUT_AUDIT.write_text(json.dumps(audit_rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TEMPLATES / "title-fusion-audit.json").write_text(json.dumps(audit_rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    cat_counts = Counter(p["category"] for p in merged)
    print(f"✅ Added {len(added)} bamboo/wood SKUs (skipped={dict(skipped)}) -> Total catalog: {len(merged)} SKUs across {len(cat_counts)} categories!")


if __name__ == "__main__":
    main()
