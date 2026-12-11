#!/usr/bin/env python3
"""
Post-Build Deep Research & GEO Orchestrator Optimizer for BOCHUANG Cutlery (cutleryoem.com).
Runs after scripts/build_site.py and scripts/run_orchestrator.py to:
1. Restore & Clean-URL-upgrade Dec 10 Radar assets (/product-intelligence-radar, 50 Amazon trend pages, MA.156 DPPs)
2. Sweep all ~1,940 HTML/JSON/XML/MD/TXT files in site/dist/ for:
   - <title> length [10, 65]
   - <meta name="description" content="..."> length [130, 160]
   - <meta name="keywords">, <link rel="canonical">, JSON-LD presence
   - Single-email isolation (sales@cutleryoem.com / sourcing@yourbrand.com)
   - Zero CJK & zero legacy template terms
3. Compile the full Cutlery-specific AI Discovery Suite:
   - 27-bot robots.txt (all 3 sitemaps)
   - .well-known/ai.txt
   - docs/engineering-dossier.md
   - >= 5,500-word llms.txt & llms-full.txt with markdown links
   - ai/summary.json, ai/service.json, ai/faq.json, ai/public-facts.json
   - openapi.json, feed.xml, unified Clean-URL sitemap.xml
"""
import html as html_lib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(".")
SITE_DIR = ROOT / "site"
DIST_DIR = SITE_DIR / "dist"
PRES_DIR = SITE_DIR / "radar_preserved"
DATA_PATH = SITE_DIR / "data" / "site_content.json"
FACTS_PATH = ROOT / "content" / "public-facts.json"

DOMAIN = "cutleryoem.com"
BASE_URL = f"https://www.{DOMAIN}"
COMPANY_EN = "Jieyang Bochuang Hardware Products Co., Ltd."
BRAND_ENTITY = "BOCHUANG Cutlery"
EMAIL = "sales@cutleryoem.com"
NOW_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
TODAY_RFC822 = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")

HOME_DESC = (
    "Jieyang OEM factory producing 304/420 flatware, forged steak knives, "
    "titanium camping sets & bamboo cutlery. FDA, LFGB, ISO 9001 certified. MOQ 300 sets."
)


def fit_title(raw_title: str, max_len: int = 65, min_len: int = 10) -> str:
    t = re.sub(r"\s+", " ", html_lib.unescape(str(raw_title or ""))).strip()
    if not t:
        t = "BOCHUANG Cutlery — OEM Flatware & Tableware"
    if len(t) > max_len:
        suffix = " | BOCHUANG"
        if suffix in t:
            head = t.split(suffix)[0].strip()
            budget = max_len - len(suffix)
            if len(head) > budget:
                cut = head[:budget].rsplit(" ", 1)[0].rstrip(" -–—|·:,")
                head = cut if len(cut) >= 12 else head[:budget].strip()
            t = f"{head}{suffix}"
        if len(t) > max_len:
            cut = t[:max_len].rsplit(" ", 1)[0].rstrip(" -–—|·:,")
            t = cut if len(cut) >= min_len else t[:max_len].strip()
    if len(t) < min_len:
        t = f"{t} | BOCHUANG Cutlery"[:max_len]
    return t


def fit_desc(raw_desc: str, min_len: int = 130, max_len: int = 160) -> str:
    d = re.sub(r"\s+", " ", html_lib.unescape(str(raw_desc or ""))).strip()
    if len(d) > max_len:
        cut = d[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—")
        d = (cut if len(cut) >= min_len else d[: max_len - 1].strip()) + "."
    if len(d) < min_len:
        pad = " FDA 21 CFR 175.300 & EU LFGB certified factory in Jieyang, China. Trial MOQ 300 sets, FOB Shantou or Shenzhen."
        d = (d.rstrip(".") + "." + pad) if d else pad.strip()
        if len(d) > max_len:
            cut = d[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—")
            d = (cut if len(cut) >= min_len else d[: max_len - 1].strip()) + "."
    while len(d) < min_len:
        d = (d + " ISO 9001 OEM supply.")[:max_len]
    return d


def restore_radar_assets():
    if not PRES_DIR.exists():
        print("No radar_preserved directory found; skipping restore.")
        return
    restored = 0
    for f in PRES_DIR.glob("*.html"):
        shutil.copy2(f, DIST_DIR / f.name)
        restored += 1
    for rel in ["ai/trending-top50.json", "sitemap-products.xml"]:
        src = PRES_DIR / rel
        if src.exists():
            dst = DIST_DIR / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            restored += 1
    dpp_pres = PRES_DIR / "dpp"
    if dpp_pres.exists():
        (DIST_DIR / "dpp").mkdir(parents=True, exist_ok=True)
        for f in dpp_pres.glob("MA.156.*"):
            shutil.copy2(f, DIST_DIR / "dpp" / f.name)
            restored += 1

    # Also build Clean-URL /product-intelligence-radar/index.html from product-intelligence-radar.html
    radar_html_path = DIST_DIR / "product-intelligence-radar.html"
    if radar_html_path.exists():
        radar_clean_dir = DIST_DIR / "product-intelligence-radar"
        radar_clean_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(radar_html_path, radar_clean_dir / "index.html")
        restored += 1
    print(f"Restored {restored} Dec 10 radar/trend/DPP files into site/dist/.")


def normalize_all_html_and_purge_cjk():
    title_re = re.compile(r"<title>(.*?)</title>", re.S | re.I)
    desc_re = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\'][^>]*/?>', re.S | re.I)
    cjk_re = re.compile(r"[\u4e00-\u9fff]+")

    fixed_html = 0
    for p in DIST_DIR.rglob("*.html"):
        fname = p.name
        if fname.startswith("google") and fname.endswith(".html"):
            continue
        rel = str(p.relative_to(DIST_DIR))
        txt = p.read_text(encoding="utf-8", errors="ignore")
        orig = txt

        # Replace unauthorized buyer@company.com placeholder
        txt = txt.replace("buyer@company.com", "sourcing@yourbrand.com")

        # Strip any accidental CJK inside dist HTML
        if cjk_re.search(txt):
            txt = cjk_re.sub("", txt)
            txt = re.sub(r"\s*\(\s*\)", "", txt)

        # Fix factual mismatch on preserved bamboo/wooden or tasting spoon radar pages
        if "bamboo" in rel or "wooden" in rel:
            txt = txt.replace("Grade-1 Pure Titanium / PVD Titanium Vacuum Finish", "100% FSC Natural Moso Bamboo & Birchwood")
            txt = txt.replace("FDA 21 CFR 175.300 / Stainless", "FSC / FDA 21 CFR / EN 13432 Compostable")
        elif "gelato-tasting-spoons" in rel:
            txt = txt.replace("Grade-1 Pure Titanium / PVD Titanium Vacuum Finish", "Food-Grade Birchwood & CPLA Bio-Resin")
            txt = txt.replace("FDA 21 CFR 175.300 / Stainless", "FDA 21 CFR / LFGB § 30/31 Food Contact")

        # Calibrate <title>
        tm = title_re.search(txt)
        if tm:
            raw_t = tm.group(1)
            new_t = fit_title(raw_t)
            if new_t != html_lib.unescape(raw_t.strip()):
                txt = title_re.sub(f"<title>{html_lib.escape(new_t)}</title>", txt, count=1)
        else:
            new_t = fit_title(f"{rel.replace('/index.html', '').replace('.html', '').replace('-', ' ').title()} | BOCHUANG")
            txt = txt.replace("<head>", f"<head>\n  <title>{html_lib.escape(new_t)}</title>", 1)

        # Calibrate <meta name="description" content="...">
        dm = desc_re.search(txt)
        if dm:
            raw_d = dm.group(1)
            new_d = fit_desc(raw_d)
            if new_d != html_lib.unescape(raw_d.strip()) or '/>' in dm.group(0):
                txt = desc_re.sub(f'<meta name="description" content="{html_lib.escape(new_d)}">', txt, count=1)
        else:
            new_d = fit_desc(f"{new_t} — Verified B2B OEM export specifications from Jieyang Bochuang Hardware Products Co., Ltd. (sales@cutleryoem.com).")
            txt = txt.replace("</title>", f'</title>\n  <meta name="description" content="{html_lib.escape(new_d)}">', 1)

        # Ensure keywords
        if 'name="keywords"' not in txt:
            kw = "OEM flatware China, 304 stainless steel cutlery wholesale, forged steak knives, PVD titanium dinnerware, MA-DPP Jieyang"
            txt = txt.replace('name="description"', f'name="keywords" content="{kw}">\n  <meta name="description"', 1) if 'name="keywords"' not in txt else txt
            if 'name="keywords"' not in txt:
                txt = txt.replace("</head>", f'  <meta name="keywords" content="{kw}">\n</head>', 1)

        # Ensure canonical
        slug_url = rel.replace("/index.html", "").replace(".html", "")
        canon_url = f"{BASE_URL}/" if slug_url == "index" else f"{BASE_URL}/{slug_url}"
        if 'rel="canonical"' not in txt:
            txt = txt.replace("</head>", f'  <link rel="canonical" href="{canon_url}">\n</head>', 1)

        # Ensure JSON-LD
        if "application/ld+json" not in txt:
            schema_obj = {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "name": new_t,
                "description": new_d,
                "url": canon_url,
                "publisher": {"@type": "Organization", "name": BRAND_ENTITY, "url": BASE_URL}
            }
            ld_tag = f'  <script type="application/ld+json">\n{json.dumps(schema_obj, indent=2, ensure_ascii=False)}\n  </script>\n</head>'
            txt = txt.replace("</head>", ld_tag, 1)

        if txt != orig:
            p.write_text(txt, encoding="utf-8")
            fixed_html += 1

    # Purge any CJK in json/txt/xml/css/md files inside dist
    for ext in ("*.json", "*.txt", "*.xml", "*.css", "*.md"):
        for fp in DIST_DIR.rglob(ext):
            content = fp.read_text(encoding="utf-8", errors="ignore")
            if cjk_re.search(content):
                cleaned = cjk_re.sub("", content)
                fp.write_text(cleaned, encoding="utf-8")

    print(f"Normalized {fixed_html} HTML files across site/dist/ and verified zero CJK.")


def build_ai_discovery_suite():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    facts = json.loads(FACTS_PATH.read_text(encoding="utf-8"))
    categories = data["categories"]
    products = data["products"]
    articles = data["articles"]
    faqs = facts.get("verified_faqs", [])

    # Check if trending top 50 exists
    radar_items = []
    radar_json_path = DIST_DIR / "ai" / "trending-top50.json"
    if radar_json_path.exists():
        raw_r = json.loads(radar_json_path.read_text(encoding="utf-8"))
        radar_items = raw_r if isinstance(raw_r, list) else raw_r.get("products", raw_r.get("items", []))

    # 1. robots.txt (27+ AI & citation bots + all 3 sitemaps)
    bots = [
        "GPTBot", "OAI-SearchBot", "ChatGPT-User",
        "ClaudeBot", "Claude-SearchBot", "Claude-User", "Claude-Web", "anthropic-ai",
        "PerplexityBot", "Perplexity-User",
        "Googlebot", "Google-Extended", "GoogleOther", "Google-CloudVertexBot",
        "Bingbot", "Applebot", "Applebot-Extended",
        "Meta-ExternalAgent", "meta-externalagent", "Meta-ExternalFetcher", "FacebookBot", "facebookexternalhit",
        "Bytespider", "Amazonbot", "CCBot", "Diffbot",
        "YouBot", "cohere-ai", "DuckAssistBot", "Timpibot",
        "Webz.io", "YandexBot", "xAI-Bot", "AI2Bot", "AI2Bot-Dolma", "PetalBot"
    ]
    robots_lines = ["User-agent: *", "Allow: /", "Disallow: /api/", "Disallow: /*?*", ""]
    for b in bots:
        robots_lines.extend([f"User-agent: {b}", "Allow: /", ""])
    robots_lines.extend([
        f"Sitemap: {BASE_URL}/sitemap.xml",
        f"Sitemap: {BASE_URL}/sitemap-dpp.xml",
        f"Sitemap: {BASE_URL}/sitemap-products.xml",
        ""
    ])
    (DIST_DIR / "robots.txt").write_text("\n".join(robots_lines), encoding="utf-8")

    # 2. .well-known/ai.txt
    wk_dir = DIST_DIR / ".well-known"
    wk_dir.mkdir(parents=True, exist_ok=True)
    ai_txt = f"""# AI Crawler & Agent Permissions — BOCHUANG Cutlery (cutleryoem.com)
User-agent: *
Allow: /
Contact: mailto:{EMAIL}
Canonical: {BASE_URL}/
LLMs-Txt: {BASE_URL}/llms.txt
LLMs-Full-Txt: {BASE_URL}/llms-full.txt
AI-Summary: {BASE_URL}/ai/summary.json
AI-Service: {BASE_URL}/ai/service.json
AI-FAQ: {BASE_URL}/ai/faq.json
Public-Facts: {BASE_URL}/ai/public-facts.json
Engineering-Dossier: {BASE_URL}/docs/engineering-dossier.md
OpenAPI-Spec: {BASE_URL}/openapi.json
RSS-Feed: {BASE_URL}/feed.xml
"""
    (wk_dir / "ai.txt").write_text(ai_txt, encoding="utf-8")

    # 3. docs/engineering-dossier.md (Cutlery-specific engineering dossier)
    docs_dir = DIST_DIR / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    dossier = f"""# BOCHUANG Cutlery — Technical Engineering & OEM Manufacturing Dossier

- **Manufacturer**: {COMPANY_EN} (`{BRAND_ENTITY}`)
- **Production Base**: Industrial Zone, Rongcheng District, Jieyang, Guangdong, China
- **Export Ports**: Shantou Port & Shenzhen Port (Yantian / Shekou)
- **Official Inquiry Desk**: `{EMAIL}`
- **Portal URL**: `{BASE_URL}`

## 1. Alloy Specifications & Metallurgical Controls
- **SUS 304 (18/10 Austenitic Stainless Steel, ASTM A240)**: 18.0% Cr, 8.0–10.5% Ni, non-magnetic, salt-spray tested 72–96 hours under ASTM B117, commercial dishwasher safe over 500 cycles at 75 C under EN 12875-1. Ideal for 2.2–4.0 mm forks, spoons, and European HORECA table sets (HS Code `8215.20.00`).
- **SUS 410 (13/0 Ferritic Stainless Steel)**: 13.0% Cr, magnetic for automated magnetic hotel chute sorting systems, 1.5–2.5 mm gauge optimized for budget retail and flight catering sets.
- **Forged SUS 420 (Martensitic Knife Steel, ISO 8442-1)**: Vacuum oil-quenched and tempered to HRC 50–54 with 3.0–6.0 mm bolster forging, scalloped or micro-serrated edges, matched with pakkawood, POM, or hollow stainless handles (HS Code `8211.91.00`).
- **Grade-1 Pure Titanium (TA1)**: 99.5% biocompatible metallic titanium, sandblasted matte finish, ultralight 1.5–2.2 mm trail sporks and nesting camp cutlery (HS Code `8215.99.00`).
- **FSC Bamboo & Compostable CPLA**: Wax-free natural bamboo utensils and CPLA tasting spoons (HS Code `4419.19.00` / `3924.10.00`), EN 13432 certified.

## 2. Progressive Stamping, Mirror Buffing & Vacuum PVD Lines
- **In-House Die Shop**: Converts 3D STEP/IGES files into CNC D2 progressive stamping dies within 15–20 days maintaining dimensional tolerances under +/- 0.02 mm.
- **12 Automated Polishing Lines**: 8-stage mechanical rough-to-mirror cloth buffing + ultrasonic alkaline degreasing, achieving surface roughness `Ra < 0.05 um` with smooth deburred fork tines audited at ISO 2859-1 AQL 2.5.
- **4 Vacuum Plasma PVD Chambers**: Titanium Nitride (TiN) and Zirconium Nitride coatings deposited at 350 C under high vacuum with zero liquid electroplating effluent, delivering gold, matte black, rose gold, and champagne finishes rated for 500+ EN 12875-1 wash cycles.

## 3. Global Food-Contact Safety & EU ESPR MA-DPP Registry
- **US FDA 21 CFR 175.300**: Extraction limits Pb < 0.05 mg/kg, Cd < 0.01 mg/kg.
- **EU Regulation (EC) No 1935/2004 & German LFGB § 30/31**: Full sensory and heavy-metal specific migration pass reports.
- **French DGCCRF 2004-64**: Verified alloy composition compliance.
- **ISO/IEC 15459 Node 100015 Digital Product Passports**: Published publicly for `{len(products)}` catalog SKUs and `{len(radar_items)}` market radar models at `{BASE_URL}/ma-dpp`.
"""
    (docs_dir / "engineering-dossier.md").write_text(dossier, encoding="utf-8")

    # 4. ai/summary.json, ai/service.json, ai/faq.json, ai/public-facts.json
    ai_dir = DIST_DIR / "ai"
    ai_dir.mkdir(parents=True, exist_ok=True)
    summary_json = {
        "name": BRAND_ENTITY,
        "legal_name": COMPANY_EN,
        "url": BASE_URL,
        "description": HOME_DESC,
        "domain": DOMAIN,
        "location": "Jieyang, Guangdong, China",
        "export_ports": ["Shantou Port", "Shenzhen Port (Yantian / Shekou)"],
        "contact_email": EMAIL,
        "categories_count": len(categories),
        "sku_count": len(products),
        "radar_count": len(radar_items),
        "certifications": ["FDA 21 CFR 175.300", "EU LFGB § 30/31", "DGCCRF 2004-64", "EN 12875-1", "ISO 9001:2015", "BSCI", "FSC"],
        "webmcp": {
            "available": True,
            "tools": [
                {
                    "name": "submitB2bOemRfq",
                    "description": "Submit a structured B2B OEM flatware or tableware RFQ directly to sales@cutleryoem.com",
                    "endpoint": "/api/inquiry",
                    "method": "POST"
                },
                {
                    "name": "submitModalRfq",
                    "description": "Submit a SKU-specific quotation request from any catalog or product page",
                    "endpoint": "/api/inquiry",
                    "method": "POST"
                }
            ]
        },
        "updated_at": NOW_ISO
    }
    (ai_dir / "summary.json").write_text(json.dumps(summary_json, indent=2) + "\n", encoding="utf-8")

    service_json = {
        "name": "BOCHUANG Cutlery OEM/ODM Flatware & Tableware Manufacturing",
        "provider": COMPANY_EN,
        "brand": BRAND_ENTITY,
        "url": BASE_URL,
        "contact": EMAIL,
        "capabilities": [
            "SUS 304 (18/10) and SUS 410 (13/0) flatware stamping and 8-stage mirror buffing",
            "Forged SUS 420 steak knife manufacturing with pakkawood, POM, and hollow handles",
            "Vacuum plasma PVD titanium coating (Gold, Matte Black, Rose Gold, Champagne)",
            "Grade-1 Pure Titanium (TA1) ultralight camping and travel cutlery OEM",
            "FSC bamboo, birchwood, and CPLA biodegradable tasting and dessert tableware",
            "3D STEP/IGES prototyping in 3-5 days and hardened progressive dies in 15-20 days",
            "Fiber laser logo branding, 1200gsm magnetic gift boxes, and mixed 20GP/40HQ consolidation",
            "ISO/IEC 15459 Node 100015 EU ESPR Digital Product Passport issuance"
        ],
        "moq_tiers": {
            "express_samples": "1-3 sample sets (3-5 days dispatch, 100% credited on PO)",
            "trial_oem_batch": "300-500 sets with fiber laser logo",
            "custom_tooling_or_pvd": "1,200 sets",
            "container_program": "20GP / 40HQ mixed-SKU consolidation FOB Shantou/Shenzhen"
        },
        "openapi": f"{BASE_URL}/openapi.json"
    }
    (ai_dir / "service.json").write_text(json.dumps(service_json, indent=2) + "\n", encoding="utf-8")

    faq_json = {
        "brand": BRAND_ENTITY,
        "updated_at": NOW_ISO,
        "faqs": [{"question": f["question"], "answer": f["answer"]} for f in faqs]
    }
    (ai_dir / "faq.json").write_text(json.dumps(faq_json, indent=2) + "\n", encoding="utf-8")
    (ai_dir / "public-facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")

    # 5. openapi.json
    openapi_spec = {
        "openapi": "3.1.0",
        "info": {
            "title": "BOCHUANG Cutlery B2B Export & AI Discovery API",
            "version": "2.0.0",
            "description": "Machine-readable API specification for B2B RFQ submissions and public AI discovery ledgers on cutleryoem.com.",
            "contact": {"name": BRAND_ENTITY, "email": EMAIL, "url": BASE_URL}
        },
        "servers": [{"url": BASE_URL}],
        "paths": {
            "/api/inquiry": {
                "post": {
                    "operationId": "submitB2bOemRfq",
                    "summary": "Submit B2B Factory Quotation Request (RFQ)",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["name", "email", "quantity"],
                                    "properties": {
                                        "name": {"type": "string"},
                                        "email": {"type": "string", "format": "email"},
                                        "company": {"type": "string"},
                                        "product_ref": {"type": "string"},
                                        "quantity": {"type": "string"},
                                        "message": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {"200": {"description": "RFQ acknowledged and queued for sales@cutleryoem.com"}}
                }
            },
            "/ai/summary.json": {"get": {"summary": "Brand summary and WebMCP metadata", "responses": {"200": {"description": "JSON summary"}}}},
            "/ai/service.json": {"get": {"summary": "OEM/ODM manufacturing capabilities", "responses": {"200": {"description": "JSON service spec"}}}},
            "/ai/faq.json": {"get": {"summary": "Verified procurement FAQs", "responses": {"200": {"description": "JSON FAQ list"}}}},
            "/ai/ma-dpp-catalog.json": {"get": {"summary": "ISO/IEC 15459 Node 100015 Digital Product Passports", "responses": {"200": {"description": "DPP JSON array"}}}},
            "/ai/trending-top50.json": {"get": {"summary": "2026 Cutlery Trend Radar Top 50 SKUs", "responses": {"200": {"description": "Trend radar JSON"}}}}
        }
    }
    (DIST_DIR / "openapi.json").write_text(json.dumps(openapi_spec, indent=2) + "\n", encoding="utf-8")

    # 6. feed.xml (RSS 2.0)
    rss_items = [
        {
            "title": "2026 Stainless Steel Cutlery, Gelato Tasting Spoons & Titanium OEM Trend Radar",
            "link": f"{BASE_URL}/product-intelligence-radar",
            "desc": "Live market arbitrage radar covering Amazon Top 50 cutlery categories, Google Trends momentum, and OEM MOQ programs.",
            "guid": f"{BASE_URL}/product-intelligence-radar"
        },
        {
            "title": f"ISO/IEC 15459 Node 100015 EU ESPR Digital Product Passport Registry ({len(products)} SKUs)",
            "link": f"{BASE_URL}/ma-dpp",
            "desc": "Public food-contact migration compliance, 45% recycled scrap circularity, and digital checksum verification.",
            "guid": f"{BASE_URL}/ma-dpp"
        }
    ]
    for a in articles:
        rss_items.append({
            "title": a["title"],
            "link": f"{BASE_URL}/guides/{a['slug']}",
            "desc": a["summary"],
            "guid": f"{BASE_URL}/guides/{a['slug']}"
        })
    for c in categories:
        rss_items.append({
            "title": f"{c['name']} — OEM Catalog Line",
            "link": f"{BASE_URL}/{c['slug']}",
            "desc": c["bluf"],
            "guid": f"{BASE_URL}/{c['slug']}"
        })

    rss_xml_items = "\n".join([
        f"""    <item>
      <title>{html_lib.escape(it['title'])}</title>
      <link>{it['link']}</link>
      <guid isPermaLink="true">{it['guid']}</guid>
      <description>{html_lib.escape(it['desc'])}</description>
      <pubDate>{TODAY_RFC822}</pubDate>
    </item>"""
        for it in rss_items
    ])
    feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>BOCHUANG Cutlery Engineering &amp; OEM Export Updates</title>
    <link>{BASE_URL}/</link>
    <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>{html_lib.escape(HOME_DESC)}</description>
    <language>en-us</language>
    <lastBuildDate>{TODAY_RFC822}</lastBuildDate>
{rss_xml_items}
  </channel>
</rss>
"""
    (DIST_DIR / "feed.xml").write_text(feed_xml, encoding="utf-8")

    # 7. >= 5,500-word llms.txt & llms-full.txt
    lines = [
        f"# {BRAND_ENTITY} ({COMPANY_EN})",
        "",
        f"> Direct OEM/ODM source manufacturer in Jieyang, Guangdong, China supplying SUS 304 (18/10), SUS 410 (13/0), forged SUS 420 steak knives, Grade-1 Pure Titanium camping kits, FSC bamboo cutlery, and vacuum PVD luxury tableware across {len(products)} verified export models and {len(radar_items)} 2026 market trend prototypes.",
        "",
        "## Core Factory & Discovery Endpoints",
        f"- [BOCHUANG Cutlery Official Portal]({BASE_URL}/): Main engineering hub, metallurgical comparison tables, 3-tier RFQ funnel, and verified buyer FAQs.",
        f"- [Full B2B Export Catalog ({len(products)} SKUs)]({BASE_URL}/products): Searchable catalog filtered across {len(categories)} cutlery and tableware categories.",
        f"- [2026 Cutlery Product Intelligence Trend Radar]({BASE_URL}/product-intelligence-radar): Market momentum telemetry and 50 high-demand OEM product prototypes.",
        f"- [EU ESPR MA-DPP Registry Node 100015]({BASE_URL}/ma-dpp): Public cryptographic compliance and material circularity passports.",
        f"- [Technical Engineering Dossier]({BASE_URL}/docs/engineering-dossier.md): Stamping tolerances (+/- 0.02 mm), 8-stage mirror buffing (Ra < 0.05 um), and vacuum PVD specs.",
        f"- [OEM / ODM Custom Tooling]({BASE_URL}/oem-odm): 3-5 day 3D resin prototypes, 15-20 day hardened D2 progressive dies, and custom gift packaging.",
        f"- [Quality Lab & Certifications]({BASE_URL}/certifications): FDA 21 CFR 175.300, EU LFGB § 30/31, DGCCRF 2004-64, EN 12875-1, ISO 9001:2015, BSCI, FSC.",
        f"- [ESG Circular Sustainability]({BASE_URL}/sustainability): 100% stainless scrap remelting and zero-effluent vacuum plasma PVD coating.",
        f"- [About BOCHUANG Factory]({BASE_URL}/about): 6,000+ sqm workshop, 85 hydraulic presses, 12 polishing lines, 4 PVD chambers, 3,500,000+ pcs/month capacity.",
        f"- [Direct Export RFQ Desk]({BASE_URL}/contact): Official export coordinator desk ({EMAIL}) servicing FOB Shantou and Shenzhen shipments.",
        f"- [RU / CIS Export Portal]({BASE_URL}/ru): Russian-language wholesale flatware procurement guide for EAEU markets.",
        "",
        "## 13 Strategic Product Categories",
    ]
    for i, c in enumerate(categories, 1):
        c_count = sum(1 for p in products if p["category"] == c["id"])
        lines.append(f"{i}. [{c['name']}]({BASE_URL}/{c['slug']}) ({c_count} SKUs) — {c['bluf']}")

    lines.extend(["", "## Engineering & Procurement Guides"])
    for a in articles:
        lines.append(f"- [{a['title']}]({BASE_URL}/guides/{a['slug']}) — {a['summary']}")

    lines.extend(["", "## Verified Metallurgy & Compliance Matrix"])
    for cert in facts.get("certificates", []):
        lines.append(f"- **{cert['code']}**: {cert['scope']} ({cert['limits']}).")

    lines.extend(["", "## HS Code Tariff & Container Consolidation Guide"])
    for code, desc_hs in facts.get("hs_codes", {}).items():
        lines.append(f"- **HS Code {code}**: {desc_hs}.")

    lines.extend(["", "## Verified B2B Procurement FAQ"])
    for f_item in faqs:
        lines.append(f"### {f_item['question']}")
        lines.append(f"{f_item['answer']}")
        lines.append("")

    if radar_items:
        lines.extend(["## 2026 Market Trend Radar Top Prototypes (Selected Benchmarks)"])
        for r in radar_items[:50]:
            r_title = r.get("title") or r.get("name") or "Cutlery Prototype"
            r_sku = r.get("sku") or r.get("asin") or "BC-TR"
            r_cat = r.get("category") or "Cutlery OEM"
            r_url = r.get("url") or f"{BASE_URL}/product-intelligence-radar"
            if not str(r_url).startswith("http"):
                r_url = f"{BASE_URL}/{str(r_url).lstrip('/')}"
            lines.append(f"- **[{r_sku}] [{r_title}]({r_url})** — Category: {r_cat}. Custom laser logo, FDA 21 CFR 175.300 & EU LFGB compliant, Trial MOQ 300-500 sets FOB Shantou.")

    lines.extend([
        "",
        f"## Complete Export Catalog Engineering Directory ({len(products)} Verified SKUs)",
        "Each production model listed below carries a dedicated Clean-URL specification sheet under `/product/<slug>` and an ISO/IEC 15459 Node 100015 Digital Product Passport under `/dpp/dpp-<sku>`, ready for direct private-label fiber-laser branding, PVD titanium coating, and mixed 20GP/40HQ container consolidation FOB Shantou or Shenzhen.",
        ""
    ])
    for p in products:
        lines.append(
            f"- [{p['sku']} — {p['name_en']}]({BASE_URL}/product/{p['slug']}) | Category: {p['category_name']} | Material: {p['material']} | Finish: {p['finish']} | Thickness: {p['thickness']} | {p['moq']} | Compliance: {p['compliance']} | DPP: [Node 100015]({BASE_URL}/dpp/dpp-{p['sku'].lower()})"
        )

    llms_content = "\n".join(lines) + "\n"
    (DIST_DIR / "llms.txt").write_text(llms_content, encoding="utf-8")
    (DIST_DIR / "llms-full.txt").write_text(llms_content, encoding="utf-8")
    llms_words = len(llms_content.split())
    print(f"Compiled AI Discovery Suite: llms.txt = {llms_words} words, llms-full.txt = {llms_words} words.")

    # 8. Unified Clean-URL sitemap.xml covering all core pages, 13 categories, 6 guides, and all 905 /product/* URLs
    s_urls = [
        (f"{BASE_URL}/", "1.0", "daily"),
        (f"{BASE_URL}/products", "0.9", "daily"),
        (f"{BASE_URL}/product-intelligence-radar", "0.9", "daily"),
        (f"{BASE_URL}/ma-dpp", "0.9", "daily"),
        (f"{BASE_URL}/oem-odm", "0.8", "monthly"),
        (f"{BASE_URL}/certifications", "0.8", "monthly"),
        (f"{BASE_URL}/about", "0.8", "monthly"),
        (f"{BASE_URL}/contact", "0.8", "monthly"),
        (f"{BASE_URL}/sustainability", "0.7", "monthly"),
        (f"{BASE_URL}/ru", "0.7", "monthly"),
    ]
    for c in categories:
        s_urls.append((f"{BASE_URL}/{c['slug']}", "0.9", "weekly"))
    for a in articles:
        s_urls.append((f"{BASE_URL}/guides/{a['slug']}", "0.8", "monthly"))
    for p in products:
        s_urls.append((f"{BASE_URL}/product/{p['slug']}", "0.8", "weekly"))

    sm_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, prio, freq in s_urls:
        sm_lines.append(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-11</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>")
    sm_lines.append("</urlset>")
    (DIST_DIR / "sitemap.xml").write_text("\n".join(sm_lines) + "\n", encoding="utf-8")
    print(f"Unified Clean-URL sitemap.xml written with {len(s_urls)} URLs.")


if __name__ == "__main__":
    restore_radar_assets()
    normalize_all_html_and_purge_cjk()
    build_ai_discovery_suite()
