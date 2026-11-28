#!/usr/bin/env python3
"""
Generate site/data/site_content.json for Jieyang Bochuang Hardware Products Co., Ltd.
Consumes real crawled & localized 792-SKU catalog across 12 Clean-URL categories.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(".")
SITE_DATA = ROOT / "site" / "data"
SITE_DATA.mkdir(parents=True, exist_ok=True)

raw_products = json.loads((ROOT / "raw_crawl" / "curated_catalog.json").read_text(encoding="utf-8"))
cat_counts = Counter(p["category"] for p in raw_products)

company_info = {
    "name_en": "Jieyang Bochuang Hardware Products Co., Ltd.",
    "name_zh": "揭阳市博创五金制品有限公司",
    "logo_text": "BOCHUANG",
    "brand_name": "BOCHUANG CUTLERY",
    "domain": "cutleryoem.com",
    "phone": "",
    "mobile": "",
    "whatsapp": "",
    "email": "sales@cutleryoem.com",
    "email_secondary": "sales@cutleryoem.com",
    "contact_person": "Overseas B2B Sales Department",
    "address": "Industrial Zone, Rongcheng District, Jieyang City, Guangdong Province, China",
    "registered_address": "Industrial Zone, Rongcheng District, Jieyang City, Guangdong Province, China",
    "port": "Shantou Port / Shenzhen Port (Yantian / Shekou)",
    "founding_year": "2018",
    "founded_date": "2018-05-18",
    "workshop_area": "6,000+ m²",
    "employees": "51–100",
    "machines": 85,
    "production_lines": 12,
    "monthly_capacity": "3,500,000+ pieces",
    "repeat_rate": "53.0%+",
    "service_score": "5.0 / 5.0",
    "slogan": "Direct OEM Manufacturer of 304/410 Stainless Steel Cutlery, Pure Titanium Camping Sets & Biodegradable Tableware",
    "slogan_sub": "Source Factory in Jieyang, Guangdong (China's Cutlery Capital) • FDA & LFGB Certified • FOB Shantou / Shenzhen Port",
    "primary_keyword": "stainless steel cutlery manufacturer",
    "secondary_keywords": "custom flatware set OEM, 304 stainless steel silverware wholesale, steak knives factory, pure titanium camping cutlery, biodegradable PLA cutlery wholesale",
    "active_catalog_skus": len(raw_products),
    "meta_description": f"Direct Jieyang manufacturer of {len(raw_products)} real export SKUs: 304/410 stainless steel cutlery sets, steak knives, pure titanium camping utensils, PVD gold flatware & PLA eco tableware.",
    "geo_region": "CN-GD",
    "geo_placename": "Jieyang, Guangdong, China",
    "geo_position": "23.5417;116.3728",
    "icbm": "23.5417, 116.3728",
    "sales_team": "Direct Factory Export Desk"
}

categories_master = [
    {
        "id": "stainless-steel-cutlery-sets",
        "name": "Stainless Steel Cutlery Sets",
        "slug": "stainless-steel-cutlery-sets",
        "sku_prefix": "BC-FL",
        "bluf": "Food-grade SUS 304 (18/8), 410, and 18/10 stainless steel flatware sets in 4, 16, 24, and 30-piece configurations with automated Grade 8 mirror and satin finishes.",
        "icon": "🍽️",
        "banner": "/images/categories/stainless-steel-cutlery-sets.jpg",
        "meta_title": "Stainless Steel Cutlery Sets Wholesale & OEM Factory | BOCHUANG",
        "meta_keywords": "stainless steel cutlery manufacturer, custom flatware set OEM, 304 stainless steel silverware wholesale, 24-piece dinnerware set factory China",
        "meta_desc": "Wholesale 304 & 18/10 stainless steel cutlery sets direct from Jieyang source factory. Mirror and satin finish 4/16/24-piece dinner sets with custom logo engraving."
    },
    {
        "id": "steak-knives-fine-dining",
        "name": "Steak Knives & Fine Dining",
        "slug": "steak-knives-fine-dining",
        "sku_prefix": "BC-SK",
        "bluf": "Forged SUS 420 (3Cr13) hardened high-carbon blades featuring razor-sharp micro-serrations and straight edges with full-tang riveted stainless and pakkawood handles.",
        "icon": "🔪",
        "banner": "/images/categories/steak-knives-fine-dining.jpg",
        "meta_title": "Forged Steak Knives & Fine Dining Tableware OEM | BOCHUANG",
        "meta_keywords": "dishwasher safe steak knife set, forged stainless steak knives wholesale, pakkawood handle steak knife OEM, restaurant dinner knife factory",
        "meta_desc": "Source commercial forged 420 stainless steel steak knives wholesale. Razor-sharp serrated blades, full-tang handles, dishwasher safe for steakhouses and retail."
    },
    {
        "id": "pvd-titanium-luxury-flatware",
        "name": "PVD Titanium Luxury Color Flatware",
        "slug": "pvd-titanium-luxury-flatware",
        "sku_prefix": "BC-PVD",
        "bluf": "Eco-friendly vacuum PVD titanium coating in matte satin black, champagne gold, rose gold, and rainbow holographic hues; tested for 500+ commercial dishwasher cycles without flaking.",
        "icon": "✨",
        "banner": "/images/categories/pvd-titanium-luxury-flatware.jpg",
        "meta_title": "PVD Titanium Gold & Matte Black Flatware Factory | BOCHUANG",
        "meta_keywords": "matte black silverware set, PVD gold flatware wholesale, rainbow titanium stainless cutlery OEM, luxury royal dinnerware supplier",
        "meta_desc": "Luxury matte black, champagne gold, rose gold and iridescent PVD titanium coated 304 cutlery sets. Zero peeling, food contact certified for retail and hospitality."
    },
    {
        "id": "pure-titanium-camping-cutlery",
        "name": "Pure Titanium & Camping Portable Cutlery",
        "slug": "pure-titanium-camping-cutlery",
        "sku_prefix": "BC-TI",
        "bluf": "Ultralight Grade-1 pure titanium (TA1) and foldable 304 stainless camping sporks, sierra bowls, and portable 3/4-piece travel sets packed in cloth pouches or wheat straw cases.",
        "icon": "🏕️",
        "banner": "/images/categories/pure-titanium-camping-cutlery.jpg",
        "meta_title": "Pure Titanium & Portable Camping Cutlery Wholesale OEM | BOCHUANG",
        "meta_keywords": "reusable travel cutlery set with case, pure titanium camping utensils wholesale, folding stainless camping cutlery OEM, outdoor picnic flatware",
        "meta_desc": "Wholesale pure titanium camping cutlery, sierra cups, and 304 portable travel knife-fork-spoon pouch sets. Ultralight OEM outdoor dining gear FOB Shantou."
    },
    {
        "id": "coffee-dessert-spoons-forks",
        "name": "Coffee, Dessert Spoons & Fruit Forks",
        "slug": "coffee-dessert-spoons-forks",
        "sku_prefix": "BC-SP",
        "bluf": "Creative long-handle iced tea stirring spoons, Korean hammered soup spoons, cherry blossom espresso spoons, hanging cup curved scoops, and two-prong pastry fruit forks.",
        "icon": "☕",
        "banner": "/images/categories/coffee-dessert-spoons-forks.jpg",
        "meta_title": "Stainless Steel Coffee Spoons & Fruit Forks Wholesale | BOCHUANG",
        "meta_keywords": "curved handle coffee spoon, stainless steel dessert spoon wholesale, fruit fork stirring spoon OEM, hammered Korean spoon factory",
        "meta_desc": "Creative bent-handle hanging cup coffee spoons, hammered soup spoons, cherry blossom espresso spoons, and stainless fruit forks wholesale direct from China."
    },
    {
        "id": "kids-stainless-steel-cutlery",
        "name": "Kids Stainless Steel Cutlery",
        "slug": "kids-stainless-steel-cutlery",
        "sku_prefix": "BC-KD",
        "bluf": "Child-safe 304 (18/8) stainless steel toddler training spoons and forks featuring rounded burr-free edges, embossed cartoon bear motifs, and portable travel cases.",
        "icon": "🧸",
        "banner": "/images/categories/kids-stainless-steel-cutlery.jpg",
        "meta_title": "Kids 304 Stainless Steel Cutlery Sets Wholesale OEM | BOCHUANG",
        "meta_keywords": "kids stainless steel cutlery set wholesale, baby training spoon fork OEM, cartoon toddler flatware factory, child safe 304 tableware",
        "meta_desc": "Wholesale food-grade 304 stainless steel kids cutlery sets with rounded safety edges and cartoon bear gift boxes. FDA & LFGB tested for baby and toddler brands."
    },
    {
        "id": "stainless-steel-chopsticks",
        "name": "Stainless Steel Chopsticks",
        "slug": "stainless-steel-chopsticks",
        "sku_prefix": "BC-CS",
        "bluf": "Food-grade SUS 304 seamless hollow anti-scald chopsticks and Grade-1 pure titanium chopsticks with laser-textured anti-slip tips and anti-roll square profiles.",
        "icon": "🥢",
        "banner": "/images/categories/stainless-steel-chopsticks.jpg",
        "meta_title": "304 Stainless Steel & Titanium Chopsticks OEM | BOCHUANG",
        "meta_keywords": "304 stainless steel chopsticks wholesale, hollow anti-scald chopsticks OEM, titanium chopsticks factory, Korean metal chopsticks",
        "meta_desc": "Wholesale 304 stainless steel hollow anti-scald chopsticks and pure titanium chopsticks. Laser engraved non-slip tips, dishwasher safe direct from Jieyang factory."
    },
    {
        "id": "stainless-steel-straws-barware",
        "name": "Metal Straws, Ice Tongs & Barware",
        "slug": "stainless-steel-straws-barware",
        "sku_prefix": "BC-BR",
        "bluf": "Reusable 304 stainless steel bent, straight, and boba straws, yerba mate bombilla filter spoon straws, hammered ice cube tongs, and stainless whiskey chilling stones.",
        "icon": "🍹",
        "banner": "/images/categories/stainless-steel-straws-barware.jpg",
        "meta_title": "Reusable Stainless Straws, Ice Tongs & Barware OEM | BOCHUANG",
        "meta_keywords": "reusable stainless steel straws wholesale, metal drinking straw set OEM, stainless ice tongs barware factory, bombilla filter spoon straw",
        "meta_desc": "Wholesale 304 reusable stainless steel drinking straws, bombilla gourd filter straws, hammered ice cube tongs, and barware sets with cleaning brushes."
    },
    {
        "id": "kitchen-utensils-baking-tools",
        "name": "Kitchen Utensils, Tongs & Baking Tools",
        "slug": "kitchen-utensils-baking-tools",
        "sku_prefix": "BC-UT",
        "bluf": "Commercial scissor-style salad and BBQ food tongs, heavy-duty manual citrus lemon juicers, pastry serving clips, egg separators, and stainless colander skimmers.",
        "icon": "🍳",
        "banner": "/images/categories/kitchen-utensils-baking-tools.jpg",
        "meta_title": "Stainless Steel Kitchen Tongs, Juicers & Baking Tools | BOCHUANG",
        "meta_keywords": "stainless steel kitchen tongs wholesale, manual lemon squeezer OEM, baking utensils factory China, BBQ salad food clip supplier",
        "meta_desc": "Wholesale stainless steel scissor salad tongs, heavy-duty manual lemon juicer presses, shell bread clips, and kitchen prep gadgets direct from Jieyang factory."
    },
    {
        "id": "biodegradable-eco-cutlery-tableware",
        "name": "Biodegradable PLA & Disposable Cutlery",
        "slug": "biodegradable-eco-cutlery-tableware",
        "sku_prefix": "BC-EC",
        "bluf": "100% compostable PLA and cornstarch bio-resin disposable knives, forks, spoons, and individually wrapped 3-in-1 takeout catering packs with high heat resistance.",
        "icon": "🌱",
        "banner": "/images/categories/biodegradable-eco-cutlery-tableware.jpg",
        "meta_title": "Biodegradable PLA & Cornstarch Disposable Cutlery OEM | BOCHUANG",
        "meta_keywords": "biodegradable PLA cutlery wholesale, cornstarch disposable fork spoon OEM, individually wrapped takeout cutlery, compostable catering flatware",
        "meta_desc": "Wholesale biodegradable PLA and cornstarch disposable knife-fork-spoon sets and individually wrapped takeout kits. Heavyweight catering grade FOB Shenzhen."
    },
    {
        "id": "ice-cream-dessert-spoons-cups",
        "name": "Ice Cream, Yogurt & Tasting Spoons",
        "slug": "ice-cream-dessert-spoons-cups",
        "sku_prefix": "BC-DS",
        "bluf": "Individually wrapped gelato and yogurt tasting spoons, compostable PLA pudding scoops, crystal-clear PS dessert spoons, and food-grade powder measuring scoops.",
        "icon": "🍨",
        "banner": "/images/categories/ice-cream-dessert-spoons-cups.jpg",
        "meta_title": "Disposable Ice Cream & Yogurt Tasting Spoons Wholesale | BOCHUANG",
        "meta_keywords": "disposable ice cream spoon wholesale, yogurt tasting spoon OEM, plastic dessert scoop factory China, PLA pudding tasting spoon",
        "meta_desc": "Bulk disposable ice cream, gelato, yogurt, and cake tasting spoons in individually wrapped or bulk packs, plus food-grade measuring scoops from Guangdong factory."
    },
    {
        "id": "bamboo-wooden-cutlery-sets",
        "name": "Bamboo & Wooden Cutlery & Spoons",
        "slug": "bamboo-wooden-cutlery-sets",
        "sku_prefix": "BC-BW",
        "bluf": "100% natural Moso bamboo and FSC acacia/beechwood spoons, honey dippers, mini spice scoops, and compostable disposable bamboo knife-fork-spoon sets for eco hospitality and retail.",
        "icon": "🎋",
        "banner": "/images/categories/bamboo-wooden-cutlery-sets.jpg",
        "meta_title": "Bamboo & Wooden Cutlery, Honey & Coffee Spoons OEM | BOCHUANG",
        "meta_keywords": "bamboo cutlery manufacturer, wooden spoon wholesale OEM, disposable bamboo knife fork spoon, acacia wood honey spoon factory, eco wooden tableware",
        "meta_desc": "Wholesale natural bamboo honey spoons, acacia wood coffee spoons, and compostable bamboo disposable knife-fork-spoon sets. FDA & LFGB certified FOB China."
    },
    {
        "id": "custom-laser-engraved-gift-packaging",
        "name": "Engraved Gift Box & Holiday Cutlery",
        "slug": "custom-laser-engraved-gift-packaging",
        "sku_prefix": "BC-GF",
        "bluf": "Turnkey private label Christmas charm spoon-and-fork gift boxes, wedding favor cutlery sets, and fiber laser engraved corporate dining gifts in rigid presentation cases.",
        "icon": "🎁",
        "banner": "/images/categories/custom-laser-engraved-gift-packaging.jpg",
        "meta_title": "Engraved Cutlery Gift Boxes & Holiday Favor Sets OEM | BOCHUANG",
        "meta_keywords": "engraved logo cutlery gift box, Christmas spoon fork gift set wholesale, wedding flatware favor OEM, corporate branded cutlery packaging",
        "meta_desc": "Wholesale Christmas charm spoon & fork gift boxes, wedding party favor cutlery sets, and custom laser engraved tableware in luxury rigid gift packaging."
    }
]

categories = [c for c in categories_master if cat_counts.get(c["id"], 0) > 0]

articles = [
    {
        "slug": "custom-flatware-set-oem-manufacturing-guide",
        "title": "Custom Flatware Set OEM: The Complete Engineering & Procurement Guide",
        "date": "2026-11-20",
        "author": "Bochuang Engineering Team",
        "summary": "A comprehensive deep dive into cold-rolling, precision blanking, 8-stage mirror polishing, and tooling lead times for private label cutlery brands.",
        "read_time": "7 min read"
    },
    {
        "slug": "304-vs-410-vs-420-cutlery-steel-grade-comparison",
        "title": "304 vs 410 vs 420: Selecting the Right Stainless Steel Grade for Cutlery",
        "date": "2026-11-15",
        "author": "Metallurgy Quality Desk",
        "summary": "Comparing nickel content, corrosion resistance, Rockwell hardness, and cost trade-offs across 18/8, 13/0, and high-carbon 420 cutlery steels.",
        "read_time": "6 min read"
    },
    {
        "slug": "pvd-titanium-coating-vs-traditional-electroplating-cutlery",
        "title": "PVD Titanium Coating vs Traditional Chemical Electroplating for Flatware",
        "date": "2026-11-10",
        "author": "Surface Finishing Lab",
        "summary": "Why physical vapor deposition (PVD) delivers superior scratch resistance, 500+ dishwasher cycle durability, and zero toxic effluent compared to water electroplating.",
        "read_time": "5 min read"
    },
    {
        "slug": "pakkawood-handle-steak-knife-care-and-oem-guide",
        "title": "Pakkawood & Wooden Handle Cutlery: Material Science, Water Sealing & OEM",
        "date": "2026-11-05",
        "author": "Woodcraft & Assembly Unit",
        "summary": "How resin-impregnated pakkawood resists moisture and warping, brass riveting tolerances, and maintenance protocols for fine dining steakhouses.",
        "read_time": "6 min read"
    },
    {
        "slug": "hospitality-commercial-flatware-procurement-standard",
        "title": "Commercial Hospitality Flatware Standard: Heavy Gauge & Dishwasher Longevity",
        "date": "2026-10-28",
        "author": "HORECA Procurement Team",
        "summary": "The critical benchmarks hotel and catering chains require: minimum 3.5mm gauge, balanced heft, passivated edges, and thermal shock resistance.",
        "read_time": "8 min read"
    },
    {
        "slug": "laser-engraved-cutlery-gift-box-packaging-options",
        "title": "Cutlery Gift Box Packaging: Magnetic Rigid Boxes vs Wood Display Chests",
        "date": "2026-10-20",
        "author": "Packaging Development",
        "summary": "Comparing 1200gsm magnetic folding boxes, EVA flocking inserts, solid beechwood chests, and cost-optimized color boxes for retail and corporate gifts.",
        "read_time": "5 min read"
    }
]

certifications = [
    {"name": "FDA 21 CFR 175.300", "body": "U.S. Food and Drug Administration", "scope": "Food Contact Surface Safety & Extraction Test", "status": "Certified"},
    {"name": "EU LFGB § 30 & § 31", "body": "TÜV Rheinland / SGS", "scope": "Heavy Metal (Pb, Cd, Cr, Ni) Release Compliance", "status": "Certified"},
    {"name": "DGCCRF Compliance", "body": "French Food Safety Authority", "scope": "French Standards on Stainless Steel Food Contact", "status": "Certified"},
    {"name": "Commercial Dishwasher Test", "body": "In-House Lab & SGS", "scope": "500+ Wash Cycles at 75°C with Detergent, Zero Tarnishing", "status": "Validated"},
    {"name": "ISO 9001:2015", "body": "Quality Management System", "scope": "Precision Tooling, Stamping, Polishing & Packaging", "status": "Certified"},
    {"name": "BSCI Social Compliance", "body": "Amfori BSCI", "scope": "Fair Labor, Safe Working Environment & Environmental Protocols", "status": "Audited"}
]

factory_stats = [
    {"val": "6,000+ m²", "label": "Modern Workshop Area"},
    {"val": f"{len(raw_products)}", "label": "Real Verified Export SKUs"},
    {"val": "85+", "label": "Precision Hydraulic Presses"},
    {"val": "12 Lines", "label": "Automated Mirror Polishing"},
    {"val": "4 Units", "label": "Vacuum PVD Titanium Chambers"},
    {"val": "500+ Cycles", "label": "Dishwasher Safety Tested"}
]

faq_items = [
    {
        "q": "What is the difference between 304 (18/8) and 410 (13/0) stainless steel flatware?",
        "a": "SUS 304 contains 18% chromium and 8% nickel, providing exceptional corrosion resistance against acidic foods, salt, and commercial dishwashing detergents. It is non-magnetic and represents the international benchmark for premium flatware. SUS 410 contains 13% chromium with no nickel; it is magnetic, highly durable, and offers an economical, cost-effective solution for mass retail and high-volume catering."
    },
    {
        "q": "Can you manufacture custom flatware designs from 3D CAD files or physical samples?",
        "a": "Yes. Bochuang operates an in-house tooling and die department. We can review your 3D CAD (.step / .iges / .dwg) files, produce rapid 3D printed resin prototypes in 3–5 days for tactile review, and complete hardened steel stamping and forming dies within 15–20 days. Physical samples can also be reverse-engineered with optical 3D scanning."
    },
    {
        "q": "Does PVD titanium coating peel, fade, or leach into food?",
        "a": "No. Unlike traditional chemical electroplating, Physical Vapor Deposition (PVD) vaporizes titanium in a high-vacuum plasma chamber at 300°C–400°C, bonding titanium nitride molecules directly to the stainless steel atomic lattice. The resulting layer is 100% inert, non-toxic, food-safe, and molecularly integrated—it will not chip, peel, or leach, and easily withstands 500+ commercial dishwasher cycles."
    },
    {
        "q": "What are your minimum order quantities (MOQ) for custom logo laser engraving?",
        "a": "For standard catalog designs with custom fiber laser logo engraving on handles or knife blades, our trial MOQ starts at just 300–500 sets. For custom stamped tooling logos (debossed during the stamping process) or custom PVD colors, MOQ is typically 1,200 sets."
    },
    {
        "q": "What testing certifications do you provide for food contact safety?",
        "a": "All Bochuang flatware is certified compliant with U.S. FDA 21 CFR 175.300 and European Union LFGB § 30 & § 31 requirements. We provide full laboratory test reports covering lead, cadmium, chromium, and nickel migration."
    },
    {
        "q": "What is the standard production lead time and port of export?",
        "a": "Standard catalog orders ship in 15–20 days; custom OEM orders requiring new tooling or specialty packaging ship in 25–30 days. Our primary export ports are Shantou Port (nearest local container hub) and Shenzhen Port (Yantian / Shekou for deep-sea global line haul)."
    }
]

site_content = {
    "company_info": company_info,
    "categories": categories,
    "products": raw_products,
    "articles": articles,
    "certifications": certifications,
    "factory_stats": factory_stats,
    "faq_items": faq_items
}

(SITE_DATA / "site_content.json").write_text(json.dumps(site_content, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Successfully generated site/data/site_content.json with {len(raw_products)} real products and {len(categories)} categories!")
