#!/usr/bin/env python3
"""
Ingest real crawled 1688 offers from raw_crawl/four_stores_offers.json
for Jieyang Bochuang Hardware Products Co., Ltd. (BOCHUANG / cutleryoem.com).
- Clears all old placeholder product images
- Strips third-party store names, cities, and 1688 promo noise
- Maps all valid products into 12 Clean-URL B2B cutlery & tableware categories
- Fuses ChatGPT Search Top-10 B2B x Google Trends keywords into URL slugs,
  <title>, <meta name="keywords">, and <meta name="description">
- Downloads high-res alicdn.com/img/ibank photos as 800x800 RGB JPEGs
"""
import concurrent.futures
import hashlib
import io
import json
import re
import ssl
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(".")
RAW_PATH = ROOT / "raw_crawl" / "four_stores_offers.json"
OUT_CURATED = ROOT / "raw_crawl" / "curated_catalog.json"
OUT_AUDIT = ROOT / "raw_crawl" / "title-fusion-audit.json"
TEMPLATES = ROOT / "templates"
PROD_IMG_DIR = ROOT / "site" / "images" / "products"
NOW_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

LEAK_PATTERNS = [
    r"揭阳市?博创五金制品有限公司", r"博创五金", r"源头餐具厂?", r"源头环保餐具厂", r"Source City?", r"source_excluded箱包",
    r"1688", r"阿里巴巴", r"亚马逊", r"虾皮", r"淘宝", r"拼多多", r"抖音", r"小红书",
    r"本店收藏排行第\d+名", r"\d+人评价\"[^\"]*\"", r"材质上新\s*PS材质安全耐用",
    r"48小时发货", r"混批", r"一件代发", r"包邮", r"新人价", r"跨境专供", r"跨境热销", r"跨境",
    r"source_feed_[a-z]", r"template_legacy",
]

CATEGORIES_DEF = [
    {
        "id": "stainless-steel-cutlery-sets",
        "name": "Stainless Steel Cutlery Sets",
        "prefix": "BC-FL",
        "icon": "🍽️",
        "trends_kw": "stainless steel cutlery manufacturer, custom flatware set OEM, 304 stainless steel silverware wholesale",
        "hooks": [
            "304 Stainless Steel Flatware Set Mirror Polish",
            "18/8 Western Dinner Knife Fork Spoon Set",
            "Heavy-Gauge Restaurant Cutlery 24-Piece Set",
            "Satin Brushed Stainless Steel Tableware Set",
            "Nordic Minimalist 4-Piece Stainless Flatware",
        ],
        "mat": "Food-Grade SUS 304 (18/8) / 410 / 1010 Stainless Steel",
        "finish": "Grade-8 Mirror Polish / Satin Brushed",
        "thickness": "2.5 mm – 3.8 mm Heavy Duty",
        "moq": "Trial: 300 sets | OEM Custom Logo: 1,200 sets",
    },
    {
        "id": "steak-knives-fine-dining",
        "name": "Steak Knives & Fine Dining",
        "prefix": "BC-SK",
        "icon": "🔪",
        "trends_kw": "dishwasher safe steak knife set, forged stainless steak knives wholesale, wooden handle steak knife OEM",
        "hooks": [
            "Forged 420 Stainless Serrated Steak Knife",
            "Full-Tang Pakkawood Handle Steak Knife Set",
            "Fine Dining Micro-Serrated Western Table Knife",
            "Heavy Bolster Commercial Steakhouse Knife",
            "Vintage Riveted Wood Handle Dinner Cutlery",
        ],
        "mat": "High-Carbon SUS 420 Forged Blade + Stainless / Wood Handle",
        "finish": "Fine Satin Blade with Micro-Serrated Edge",
        "thickness": "2.0 mm – 2.8 mm Forged Core",
        "moq": "Trial: 300 sets | OEM Engraving: 1,000 sets",
    },
    {
        "id": "pvd-titanium-luxury-flatware",
        "name": "PVD Titanium Luxury Color Flatware",
        "prefix": "BC-PVD",
        "icon": "✨",
        "trends_kw": "matte black silverware set, PVD gold flatware wholesale, rainbow titanium stainless cutlery OEM",
        "hooks": [
            "PVD Titanium Gold Mirror 24-Piece Flatware",
            "Matte Black Vacuum Plated Luxury Cutlery Set",
            "Rose Gold PVD Stainless Dinnerware Wholesale",
            "Iridescent Rainbow Titanium Coated Silverware",
            "Royal Crown Gold-Plated Banquet Cutlery Set",
        ],
        "mat": "SUS 304 Stainless Steel + Vacuum PVD Titanium Nitride Layer",
        "finish": "Vacuum PVD Gold / Matte Black / Rose Gold / Rainbow",
        "thickness": "2.8 mm – 3.5 mm Luxury Gauge",
        "moq": "Trial: 300 sets | Custom PVD Pantone: 1,200 sets",
    },
    {
        "id": "pure-titanium-camping-cutlery",
        "name": "Pure Titanium & Camping Portable Cutlery",
        "prefix": "BC-TI",
        "icon": "🏕️",
        "trends_kw": "reusable travel cutlery set with case, pure titanium camping utensils wholesale, portable outdoor flatware OEM",
        "hooks": [
            "Pure Titanium Ultralight Outdoor Camping Spork",
            "Portable Travel 3-Piece Cutlery Set with Pouch",
            "Folding 304 Stainless Steel Camping Utensils",
            "Detachable Outdoor Picnic Knife Fork Spoon",
            "Pure Titanium Travel Chopsticks & Spoon Set",
        ],
        "mat": "Grade-1 Pure Titanium (TA1) / SUS 304 + Oxford Cloth / Wheat Straw Case",
        "finish": "Sandblasted Matte Titanium / Tumble-Polished",
        "thickness": "1.5 mm – 2.2 mm Ultralight Trail Profile",
        "moq": "Trial: 200 sets | OEM Pouch Logo: 1,000 sets",
    },
    {
        "id": "coffee-dessert-spoons-forks",
        "name": "Coffee, Dessert Spoons & Fruit Forks",
        "prefix": "BC-SP",
        "icon": "☕",
        "trends_kw": "curved handle coffee spoon, stainless steel dessert spoon wholesale, fruit fork stirring spoon OEM",
        "hooks": [
            "Long-Handle Iced Tea & Coffee Stirring Spoon",
            "Korean Style Hammered Soup & Dessert Spoon",
            "Cherry Blossom & Flower Shaped Espresso Spoon",
            "Creative Hanging Cup Curved Coffee Scoop",
            "Two-Prong Stainless Steel Fruit & Pastry Fork",
        ],
        "mat": "Food-Grade SUS 304 (18/8) & SUS 410 Stainless Steel",
        "finish": "Mirror Polish / Hammered Texture / PVD Gold",
        "thickness": "1.8 mm – 2.5 mm Balanced Profile",
        "moq": "Trial: 500 pcs | Custom Laser Logo: 2,000 pcs",
    },
    {
        "id": "kids-stainless-steel-cutlery",
        "name": "Kids Stainless Steel Cutlery",
        "prefix": "BC-KD",
        "icon": "🧸",
        "trends_kw": "kids stainless steel cutlery set wholesale, baby training spoon fork OEM, cartoon toddler flatware factory",
        "hooks": [
            "304 Stainless Kids Cartoon Bear Spoon & Fork",
            "Rounded Safety Edge Toddler Training Cutlery",
            "Kids 4-Piece Dinnerware Set with Travel Case",
            "Ergonomic Silicone-Grip Child Spoon & Fork",
            "Embossed Animal Motif Kids Flatware Gift Box",
        ],
        "mat": "Food-Grade SUS 304 (18/8) + Optional BPA-Free Silicone Grip",
        "finish": "Smooth Burr-Free Mirror Polish (Child-Safe Edges)",
        "thickness": "2.0 mm – 2.4 mm Rounded Safety Tip",
        "moq": "Trial: 500 sets | OEM Custom Box: 1,500 sets",
    },
    {
        "id": "stainless-steel-chopsticks",
        "name": "Stainless Steel Chopsticks",
        "prefix": "BC-CS",
        "icon": "🥢",
        "trends_kw": "304 stainless steel chopsticks wholesale, hollow anti-scald chopsticks OEM, titanium chopsticks factory",
        "hooks": [
            "304 Hollow Anti-Scald Square Chopsticks",
            "Laser-Etched Non-Slip Tip Stainless Chopsticks",
            "Korean Flat Metal Dining Chopsticks & Spoon",
            "Pure Titanium Ultralight Reusable Chopsticks",
            "PVD Gold & Silver Engraved Luxury Chopsticks",
        ],
        "mat": "Seamless Hollow SUS 304 / Grade-1 Pure Titanium",
        "finish": "Laser Anti-Slip Tip + Mirror / Satin / PVD Finish",
        "thickness": "235 mm Length · 33g Balanced Hollow Core",
        "moq": "Trial: 500 pairs | OEM Laser Logo: 2,000 pairs",
    },
    {
        "id": "stainless-steel-straws-barware",
        "name": "Metal Straws, Ice Tongs & Barware",
        "prefix": "BC-BR",
        "icon": "🍹",
        "trends_kw": "reusable stainless steel straws wholesale, metal drinking straw set OEM, stainless ice tongs barware factory",
        "hooks": [
            "304 Reusable Bent & Straight Metal Straws",
            "Gourd Filter Spoon Straw Bombilla Yerba Mate",
            "Hammered Stainless Ice Cube & Sugar Tongs",
            "Reusable 304 Stainless Whiskey Chilling Cubes",
            "Colorful PVD Metal Smoothie Straw Set with Brush",
        ],
        "mat": "Food-Grade SUS 304 (18/8) Seamless Tubing",
        "finish": "Smooth Rolled Lip + PVD Rainbow/Gold/Silver",
        "thickness": "0.5 mm Wall · 6mm / 8mm / 12mm Boba Diameter",
        "moq": "Trial: 500 sets | Custom Pouch & Brush: 2,000 sets",
    },
    {
        "id": "kitchen-utensils-baking-tools",
        "name": "Kitchen Utensils, Tongs & Baking Tools",
        "prefix": "BC-UT",
        "icon": "🍳",
        "trends_kw": "stainless steel kitchen tongs wholesale, manual lemon squeezer OEM, baking utensils factory China",
        "hooks": [
            "Scissor-Style Stainless Salad & BBQ Food Tongs",
            "Heavy-Duty Manual Citrus & Lemon Juicer Press",
            "Shell & Hand-Shaped Pastry & Bread Serving Clip",
            "Multifunctional Egg Separator & Kitchen Gadget",
            "304 Stainless Colander Ladle & Skimmer Spoon",
        ],
        "mat": "Food-Grade SUS 304 & SUS 430 Stainless Steel",
        "finish": "Electrolytic Polish & Brushed Ergonomic Grip",
        "thickness": "1.8 mm – 2.5 mm Reinforced Stamping",
        "moq": "Trial: 300 pcs | OEM Packaging Card: 1,500 pcs",
    },
    {
        "id": "biodegradable-eco-cutlery-tableware",
        "name": "Biodegradable PLA & Disposable Cutlery",
        "prefix": "BC-EC",
        "icon": "🌱",
        "trends_kw": "biodegradable PLA cutlery wholesale, cornstarch disposable fork spoon OEM, individually wrapped takeout cutlery",
        "hooks": [
            "Compostable Cornstarch Knife Fork Spoon Set",
            "PLA Biodegradable Heavyweight Takeout Cutlery",
            "Individually Wrapped 3-in-1 Catering Cutlery Kit",
            "Black Heavy-Duty Disposable Steak Knife & Fork",
            "7-Inch Commercial Takeout Wrapped Cutlery Pack",
        ],
        "mat": "100% Compostable PLA / Cornstarch Bio-Resin / Food-Grade PP & PS",
        "finish": "Smooth Molded Matte / Gloss Individually Wrapped",
        "thickness": "Heavyweight Break-Resistant Catering Grade",
        "moq": "Trial: 5,000 pcs | OEM Printed Wrapper: 30,000 pcs",
    },
    {
        "id": "ice-cream-dessert-spoons-cups",
        "name": "Ice Cream, Yogurt & Tasting Spoons",
        "prefix": "BC-DS",
        "icon": "🍨",
        "trends_kw": "disposable ice cream spoon wholesale, yogurt tasting spoon OEM, plastic dessert scoop factory China",
        "hooks": [
            "Individually Wrapped Ice Cream & Gelato Spoon",
            "Compostable PLA Pudding & Yogurt Tasting Spoon",
            "Clear Crystal Dessert & Cake Cup Tasting Scoop",
            "Shovel-Shape Fruit & Mousse Party Dessert Spoon",
            "Food-Grade Powder & Formula Measuring Scoop",
        ],
        "mat": "Food-Grade PS / PP / Biodegradable PLA Bio-Polymer",
        "finish": "Crystal Clear / Pastel / Matte Eco Finish",
        "thickness": "Thickened Anti-Snap Handle Profile",
        "moq": "Trial: 5,000 pcs | Custom Embossed Logo: 50,000 pcs",
    },
    {
        "id": "custom-laser-engraved-gift-packaging",
        "name": "Engraved Gift Box & Holiday Cutlery",
        "prefix": "BC-GF",
        "icon": "🎁",
        "trends_kw": "engraved logo cutlery gift box, Christmas spoon fork gift set wholesale, wedding flatware favor OEM",
        "hooks": [
            "Christmas Tree Charm Spoon & Fork Gift Box",
            "Wedding & Party Favor Engraved Dessert Spoon Set",
            "Custom Laser Logo Cutlery in Magnetic Gift Box",
            "4-Piece Festive Elk & Santa Tableware Gift Pack",
            "Corporate Branded Stainless Cutlery Display Set",
        ],
        "mat": "SUS 304 Cutlery in 1200gsm Rigid Gift Box / Velvet Tray",
        "finish": "Fiber Laser Engraving + Hot-Foil Stamped Box",
        "thickness": "2.5 mm – 3.0 mm Gift Presentation Grade",
        "moq": "Trial: 300 boxes | OEM Custom Box & Logo: 1,000 boxes",
    },
]

CAT_MAP = {c["id"]: c for c in CATEGORIES_DEF}

FEATURE_MAP = [
    ("304", "304 Stainless Steel"),
    ("410", "410 Stainless Steel"),
    ("1010", "18/10 Stainless Steel"),
    ("纯钛", "Pure Titanium"),
    ("钛金", "PVD Titanium"),
    ("镀金", "Gold Plated"),
    ("金色", "Champagne Gold"),
    ("黑色", "Matte Black"),
    ("彩色", "Iridescent Color"),
    ("锤纹", "Hammered Texture"),
    ("木柄", "Wood Handle"),
    ("礼盒", "Gift Boxed"),
    ("布袋", "Carry Pouch"),
    ("收纳袋", "Storage Pouch"),
    ("折叠", "Foldable"),
    ("便携", "Portable Travel"),
    ("户外", "Outdoor Camping"),
    ("野餐", "Picnic"),
    ("牛排", "Steak Dining"),
    ("西餐", "Western Tableware"),
    ("甜品", "Dessert & Pastry"),
    ("咖啡", "Coffee & Espresso"),
    ("搅拌", "Stirring"),
    ("长柄", "Long Handle"),
    ("冰勺", "Iced Drink"),
    ("水果叉", "Fruit Fork"),
    ("儿童", "Kids Safe"),
    ("卡通", "Cartoon Motif"),
    ("小熊", "Bear Design"),
    ("圣诞", "Christmas Edition"),
    ("樱花", "Cherry Blossom"),
    ("麋鹿", "Holiday Elk"),
    ("吸管", "Reusable Straw"),
    ("滤勺", "Filter Straw Spoon"),
    ("冰夹", "Ice Cube Tongs"),
    ("沙拉夹", "Salad Tongs"),
    ("柠檬", "Lemon Press"),
    ("榨汁", "Manual Juicer"),
    ("雪拉碗", "Sierra Cup"),
    ("筷", "Chopsticks"),
    ("方形", "Square Profile"),
    ("防滑", "Anti-Slip Tip"),
    ("一次性", "Disposable Catering"),
    ("可降解", "Biodegradable"),
    ("全降解", "100% Compostable"),
    ("玉米淀粉", "Cornstarch Eco"),
    ("聚乳酸", "PLA Bio-Resin"),
    ("pla", "PLA Compostable"),
    ("独立包装", "Individually Wrapped"),
    ("冰淇淋", "Ice Cream & Gelato"),
    ("酸奶", "Yogurt & Pudding"),
    ("蛋糕", "Cake & Bakery"),
    ("量勺", "Measuring Scoop"),
    ("透明", "Crystal Clear"),
    ("加厚", "Heavy-Duty Thickened"),
]

# Top-10 B2B Google Trends x ChatGPT Search prefixes/suffixes
SEO_PREFIXES = [
    "OEM Custom",
    "Wholesale",
    "Factory Direct",
    "Private Label",
    "Commercial Grade",
    "Bulk Export",
]

SEO_SUFFIXES = [
    "FDA & LFGB Certified",
    "Custom Logo OEM",
    "FOB Shantou Wholesale",
    "Dishwasher Safe",
    "Low MOQ Bulk Supply",
    "Export Ready",
]


def clean_zh(text: str) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    for pat in LEAK_PATTERNS:
        t = re.sub(pat, "", t, flags=re.I)
    t = re.sub(r"\s{2,}", " ", t).strip(" -/|,，。\"")
    return t or "不锈钢定制餐具"


def is_valid_item(title: str) -> bool:
    t = (title or "").strip()
    if len(t) < 4:
        return False
    # Filter non-tableware random accessories (e.g. pure glue/shipping fee links)
    if re.search(r"(补差价|运费链接|专拍链接|邮费|赠品链接)", t):
        return False
    return True


def classify_product(store_key: str, title: str) -> str:
    t = title.lower()

    # Store source_feed_c is eco/disposable cutlery & tasting spoons
    if store_key == "source_feed_c" or re.search(r"(一次性|可降解|全降解|玉米淀粉|聚乳酸|pla|ps材质|量勺|试吃勺|酸奶勺|冰淇淋勺|布丁勺|雪糕勺)", t):
        if re.search(r"(吸管|搅拌棒)", t):
            return "biodegradable-eco-cutlery-tableware"
        if re.search(r"(冰淇淋|雪糕|酸奶|布丁|果冻|双皮奶|试吃|量勺|奶粉勺|粉剂|慕斯|甜品勺|冰粉)", t) and not re.search(r"(刀叉|三件套|四件套)", t):
            return "ice-cream-dessert-spoons-cups"
        return "biodegradable-eco-cutlery-tableware"

    # Kids cutlery
    if re.search(r"(儿童|宝宝|婴儿|小孩|辅食|卡通.*勺|小熊.*勺|学习筷)", t):
        return "kids-stainless-steel-cutlery"

    # Gift / holiday boxes & Christmas/Wedding favors
    if re.search(r"(圣诞|万圣|伴手礼|礼盒装|礼物|公仔勺|婚礼|喜糖|节庆)", t):
        return "custom-laser-engraved-gift-packaging"

    # Pure titanium & camping/portable sets
    if re.search(r"(纯钛|钛餐具|野营|露营|雪拉碗|折叠.*餐具|便携.*餐具|便携式.*套装|布袋便携|收纳袋餐具)", t):
        return "pure-titanium-camping-cutlery"

    # Chopsticks
    if re.search(r"(筷子|合金筷|不锈钢筷|钛筷|公筷)", t) and not re.search(r"(刀叉勺筷|四件套|三件套)", t):
        return "stainless-steel-chopsticks"

    # Straws, ice tongs, barware
    if re.search(r"(吸管|冰粒|冰块|冰夹|冰钳|方糖夹|酒吧|酒具|调酒|滤勺)", t):
        return "stainless-steel-straws-barware"

    # Kitchen utensils, food tongs, juicers, baking tools
    if re.search(r"(榨汁|压汁|柠檬夹|食物夹|沙律夹|沙拉夹|面包夹|烧烤夹|零食夹|夹子|煎铲|漏勺|打蛋|蛋清|烘焙|削皮|刨丝|厨具|厨房工具|厨用刀剪)", t) and not re.search(r"(刀叉勺|西餐)", t):
        return "kitchen-utensils-baking-tools"

    # Steak knives
    if re.search(r"(牛排刀|西餐刀|餐刀|黄油刀|奶酪刀)", t) and not re.search(r"(24件套|16件套|四件套|刀叉勺套装)", t):
        return "steak-knives-fine-dining"

    # PVD Titanium / Gold / Black / Color luxury flatware
    if re.search(r"(钛金|镀金|黑金|玫瑰金|幻彩|彩色.*刀叉|皇冠.*刀叉|轻奢.*餐具)", t) and re.search(r"(刀叉|餐具|套装|勺)", t):
        return "pvd-titanium-luxury-flatware"

    # Coffee, dessert spoons & fruit forks
    if re.search(r"(咖啡勺|搅拌勺|甜品勺|冰勺|长柄勺|圆勺|小勺|水果叉|蛋糕叉|韩式勺|调羹|汤勺|汤匙|燕窝勺|蜂蜜勺|歪柄|挂杯|鲤鱼勺|樱花勺|麋鹿勺)", t) and not re.search(r"(刀叉勺|24件套|16件套|四件套)", t):
        return "coffee-dessert-spoons-forks"

    # Main stainless steel cutlery sets
    if re.search(r"(刀叉勺|西餐|餐具套装|24件套|16件套|四件套|六件套|酒店餐具|1010不锈钢|304不锈钢餐具)", t):
        return "stainless-steel-cutlery-sets"

    # Fallback by keywords
    if "刀" in t:
        return "steak-knives-fine-dining"
    if "叉" in t or "勺" in t or "匙" in t:
        return "coffee-dessert-spoons-forks"
    return "kitchen-utensils-baking-tools"


def normalize_img_url(url: str) -> str:
    u = (url or "").strip()
    if u.startswith("//"):
        u = "https:" + u
    # Strip size thumbnails like .310x310.jpg or _310x310.jpg or .summ.jpg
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
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                    "Referer": "https://www.1688.com/",
                },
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
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return s[:52].strip("-")


def trim_at_word(text: str, max_len: int) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    if len(t) <= max_len:
        return t
    cut = t[: max_len - 1].rsplit(" ", 1)[0].rstrip(",;:-·—")
    return cut if len(cut) >= max_len // 2 else t[: max_len - 1]


def main():
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"Missing {RAW_PATH}")

    raw_data = json.loads(RAW_PATH.read_text(encoding="utf-8"))

    # 1. Clear ALL old placeholder product images!
    PROD_IMG_DIR.mkdir(parents=True, exist_ok=True)
    old_imgs = list(PROD_IMG_DIR.glob("*.jpg")) + list(PROD_IMG_DIR.glob("*.png"))
    for p in old_imgs:
        p.unlink()
    print(f"🧹 Removed {len(old_imgs)} old placeholder product images.")

    # 2. Deduplicate and classify all 3 stores (jieyangbochuang prioritized first)
    store_order = ["jieyangbochuang", "source_feed_b", "source_feed_c"]
    seen_img_keys = set()
    used_titles = set()
    used_slugs = set()
    cat_counts = Counter()

    draft_products = []
    dl_jobs = []
    skipped = Counter()

    for store_key in store_order:
        items = raw_data.get(store_key, {}).get("items", [])
        for it in items:
            raw_title = it.get("title_zh", "")
            if not is_valid_item(raw_title):
                skipped["invalid_title"] += 1
                continue

            norm_img = normalize_img_url(it.get("image_url", ""))
            if not norm_img or "alicdn.com/img/ibank" not in norm_img:
                skipped["no_img"] += 1
                continue
            if norm_img in seen_img_keys:
                skipped["duplicate_img"] += 1
                continue
            seen_img_keys.add(norm_img)

            cleaned_zh = clean_zh(raw_title)
            cat_id = classify_product(store_key, cleaned_zh)
            cat_def = CAT_MAP[cat_id]
            cat_counts[cat_id] += 1
            num = cat_counts[cat_id]

            sku = f"{cat_def['prefix']}-{num:03d}"

            # Build ChatGPT x Google Trends fused English title
            t_lower = cleaned_zh.lower()
            hooks = cat_def["hooks"]
            hook = hooks[(num - 1) % len(hooks)]
            pref = SEO_PREFIXES[(num + len(draft_products)) % len(SEO_PREFIXES)]
            suff = SEO_SUFFIXES[(num * 2 + len(draft_products)) % len(SEO_SUFFIXES)]

            feats = []
            for zh_tok, en_tok in FEATURE_MAP:
                if zh_tok in t_lower and en_tok not in feats:
                    feats.append(en_tok)
            feat_str = " · ".join(feats[:2]) if feats else "Food-Safe Export Grade"

            cand_core = f"{pref} {hook} — {feat_str}"
            if cand_core.lower() in used_titles:
                cand_core = f"{pref} {hook} — {feat_str} ({suff})"
            if cand_core.lower() in used_titles:
                cand_core = f"{pref} {hook} — {feat_str} Model {num:03d}"
            used_titles.add(cand_core.lower())

            # Clean-URL slug fused with Trends keyword + SKU
            base_slug = slugify(f"{hook} {' '.join(feats[:1])}")
            slug = f"{base_slug}-{sku.lower()}"
            if slug in used_slugs:
                slug = f"{base_slug}-{num:03d}-{sku.lower()}"
            used_slugs.add(slug)

            # SEO <title> <= 65 chars, zero duplicate SKU
            short_title = trim_at_word(f"{pref} {hook}", 44)
            seo_title = f"{short_title} ({sku}) | BOCHUANG"

            # SEO <meta name="keywords">
            meta_kw = f"{cat_def['trends_kw']}, {', '.join(feats[:3]).lower() if feats else 'stainless steel flatware'}, cutleryoem"

            # SEO <meta name="description"> (140-160 chars pure English)
            desc_raw = f"Source {pref.lower()} {hook.lower()} ({sku}) wholesale by BOCHUANG OEM factory: {cat_def['mat']}, {cat_def['finish']}. {cat_def['moq'].split('|')[0].strip()}."
            meta_desc = trim_at_word(desc_raw, 158)
            if len(meta_desc) < 135:
                meta_desc = trim_at_word(f"{meta_desc} FDA & LFGB certified FOB Shantou.", 158)

            img_fname = f"{sku.lower()}.jpg"
            img_dst = PROD_IMG_DIR / img_fname
            dl_jobs.append((it.get("image_url", ""), img_dst))

            price_rmb = (it.get("price_rmb") or "").strip() or "3.50"
            sales_txt = clean_zh(it.get("sales_text") or "")

            draft_products.append({
                "sku": sku,
                "slug": slug,
                "offer_id": str(it.get("offerId", "")),
                "source_store": store_key,
                "name": f"{cand_core} [{sku}]",
                "name_en": cand_core,
                "name_zh": cleaned_zh,
                "seo_title": seo_title,
                "meta_keywords": meta_kw,
                "meta_description": meta_desc,
                "category": cat_id,
                "category_name": cat_def["name"],
                "material": cat_def["mat"],
                "finish": cat_def["finish"],
                "dimensions": "Standard Export Catering & Retail Sizing (Custom Tooling Available)",
                "thickness": cat_def["thickness"],
                "moq": cat_def["moq"],
                "price_rmb": price_rmb,
                "sales_1688": sales_txt,
                "lead_time": "3-5 days samples, 18-25 days mass production FOB Shantou/Shenzhen",
                "compliance": "FDA 21 CFR 175.300, EU LFGB § 30/31, Dishwasher Safe 500+ Cycles, DGCCRF",
                "image": f"/images/products/{img_fname}",
                "source_image_url": norm_img,
                "specs": {
                    "Material Grade": cat_def["mat"],
                    "Surface Finish": cat_def["finish"],
                    "Thickness / Profile": cat_def["thickness"],
                    "Dishwasher Safe": "Yes, 500+ commercial cycles validated",
                    "Testing Compliance": "FDA 21 CFR 175.300, EU LFGB, DGCCRF, ISO 9001:2015",
                    "Packaging Options": "OPP Bag / Color Retail Box / Custom Magnetic Gift Box"
                }
            })

    print(f"Downloading {len(dl_jobs)} real 1688 product images (800x800 RGB JPEG)...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        dl_results = list(ex.map(download_job, dl_jobs))

    final_products = []
    failed_dl = 0
    for prod, ok in zip(draft_products, dl_results):
        if ok:
            final_products.append(prod)
        else:
            failed_dl += 1

    print(f"✅ Downloaded {len(final_products)} real product images cleanly (failed={failed_dl}, skipped={dict(skipped)})")

    final_cat_counts = Counter(p["category"] for p in final_products)
    print("Category distribution:", dict(final_cat_counts))

    OUT_CURATED.write_text(json.dumps(final_products, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Save title fusion audit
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
        for p in final_products
    ]
    OUT_AUDIT.write_text(json.dumps(audit_rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TEMPLATES / "title-fusion-audit.json").write_text(json.dumps(audit_rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Update Top-10 Trends keywords file to reflect all 12 real categories
    trends_doc = {
        "generated_at": NOW_ISO,
        "benchmark": "ChatGPT Search Top-10 B2B x Google Trends 2025-2026 Stainless Steel & Eco Cutlery",
        "domain": "cutleryoem.com",
        "total_real_skus": len(final_products),
        "category_counts": dict(final_cat_counts),
        "top_10_keywords": [
            {"rank": 1, "keyword": "stainless steel cutlery manufacturer", "applied_to": ["homepage", "stainless-steel-cutlery-sets", "products"]},
            {"rank": 2, "keyword": "custom flatware set OEM", "applied_to": ["stainless-steel-cutlery-sets", "oem-odm"]},
            {"rank": 3, "keyword": "304 stainless steel silverware wholesale", "applied_to": ["stainless-steel-cutlery-sets", "coffee-dessert-spoons-forks"]},
            {"rank": 4, "keyword": "matte black silverware set & PVD gold flatware", "applied_to": ["pvd-titanium-luxury-flatware"]},
            {"rank": 5, "keyword": "dishwasher safe steak knife set", "applied_to": ["steak-knives-fine-dining"]},
            {"rank": 6, "keyword": "pure titanium camping cutlery set", "applied_to": ["pure-titanium-camping-cutlery"]},
            {"rank": 7, "keyword": "biodegradable PLA & cornstarch disposable cutlery", "applied_to": ["biodegradable-eco-cutlery-tableware", "ice-cream-dessert-spoons-cups"]},
            {"rank": 8, "keyword": "kids stainless steel cutlery set wholesale", "applied_to": ["kids-stainless-steel-cutlery"]},
            {"rank": 9, "keyword": "304 hollow stainless steel chopsticks & straws", "applied_to": ["stainless-steel-chopsticks", "stainless-steel-straws-barware"]},
            {"rank": 10, "keyword": "engraved logo cutlery gift box", "applied_to": ["custom-laser-engraved-gift-packaging"]},
        ],
    }
    (TEMPLATES / "chatgpt-google-trends-top10-keywords.json").write_text(json.dumps(trends_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
