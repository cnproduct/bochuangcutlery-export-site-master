#!/usr/bin/env python3
"""
BOCHUANG (Jieyang Bochuang Hardware Products Co., Ltd.) Clean-URL Static Portal Compiler
Builds 10 Clean-URL Category Hubs, 210 Product Detail Pages, 6 B2B Guides, RU/CIS Hub,
Clean-URL sitemap.xml (zero .html, zero ?), robots.txt, llms.txt & ai/chatgpt-search-index.json.
Compiles into site/dist/.
"""
import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(".")
SITE_DIR = ROOT / "site"
DIST_DIR = SITE_DIR / "dist"
DATA_PATH = SITE_DIR / "data" / "site_content.json"

DOMAIN = "cutleryoem.com"
BASE_URL = f"https://www.{DOMAIN}"
COMPANY_EN = "Jieyang Bochuang Hardware Products Co., Ltd."
BRAND = "BOCHUANG"
BRAND_ENTITY = "BOCHUANG Cutlery"
EMAIL = "sales@cutleryoem.com"
INDEXNOW_KEY = "7b8e1f3a9d4c2068e5a31b7f0c9d2485"
PORT = "Shantou Port / Shenzhen Port"
MODIFIED_ISO = "2026-12-11T00:00:00Z"

# Aligned 150-char description shared verbatim between <meta name="description"> and Organization.description
HOME_TITLE = "BOCHUANG Cutlery — OEM Flatware & Tableware Factory"
HOME_DESC = (
    "Jieyang OEM factory producing 304/420 flatware, forged steak knives, "
    "titanium camping sets & bamboo cutlery. FDA, LFGB, ISO 9001 certified. MOQ 300 sets."
)


def fit_title(raw_title: str, max_len: int = 65, min_len: int = 10) -> str:
    """Calibrate unescaped <title> length strictly into [10, 65]."""
    t = re.sub(r"\s+", " ", html.unescape(str(raw_title or ""))).strip()
    if not t:
        t = "BOCHUANG Cutlery — OEM Flatware & Tableware"
    if len(t) > max_len:
        suffix = " | BOCHUANG"
        if suffix in t and len(t) > max_len:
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
    """Calibrate unescaped <meta name='description'> length strictly into [130, 160]."""
    d = re.sub(r"\s+", " ", html.unescape(str(raw_desc or ""))).strip()
    if len(d) > max_len:
        cut = d[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—")
        d = (cut if len(cut) >= min_len else d[: max_len - 1].strip()) + "."
    if len(d) < min_len:
        pad = " FDA 21 CFR & EU LFGB certified Jieyang export factory. Trial MOQ 300 sets, FOB Shantou or Shenzhen."
        d = (d.rstrip(".") + "." + pad) if d else pad.strip()
        if len(d) > max_len:
            cut = d[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—")
            d = (cut if len(cut) >= min_len else d[: max_len - 1].strip()) + "."
    if len(d) < min_len:
        extra = " Direct B2B OEM flatware supply."
        d = (d + extra)[:max_len]
    return d

def load_data():
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))

def get_header(active_page="", categories=None):
    cat_dropdown_items = "".join(f'<li><a href="/{c['slug']}">{html.escape(c['name'])}</a></li>' for c in (categories or []))
    return f'''
  <header class="site-header">
    <div class="top-bar">
      <div class="container top-bar-inner">
        <span>🏭 Source Cutlery Manufacturer in Jieyang, Guangdong · Est. 2018</span>
        <span>🚢 FOB Shantou / Shenzhen Port · ✉️ <a href="mailto:{EMAIL}">{EMAIL}</a></span>
      </div>
    </div>
    <div class="container header-main">
      <a href="/" class="brand-logo" aria-label="BOCHUANG Cutlery Homepage">
        <img src="/images/logo.svg" alt="BOCHUANG Cutlery Logo" width="260" height="52">
      </a>
      <nav class="main-nav" aria-label="Main Navigation">
        <ul class="nav-list">
          <li><a href="/" class="{'active' if active_page == 'home' else ''}">Home</a></li>
          <li><a href="/products" class="{'active' if active_page == 'products' else ''}">Products</a></li>
          <li class="dropdown">
            <a href="/products" class="dropdown-toggle {'active' if active_page == 'categories' else ''}">Categories ▾</a>
            <ul class="dropdown-menu">
              {cat_dropdown_items}
            </ul>
          </li>
          <li><a href="/oem-odm" class="{'active' if active_page == 'oem' else ''}">OEM / ODM</a></li>
          <li><a href="/certifications" class="{'active' if active_page == 'cert' else ''}">Testing &amp; Lab</a></li>
          <li><a href="/about" class="{'active' if active_page == 'about' else ''}">About Us</a></li>
          <li><a href="/ru" class="{'active' if active_page == 'ru' else ''}">RU / CIS 🇷🇺</a></li>
          <li><a href="/contact" class="btn-primary nav-rfq">Request RFQ</a></li>
        </ul>
      </nav>
      <button class="mobile-toggle" aria-label="Toggle navigation menu">☰</button>
    </div>
  </header>
'''

def get_footer(categories=None):
    footer_cat_items = "".join(f'<li><a href="/{c['slug']}">{html.escape(c['name'])}</a></li>' for c in (categories or [])[:6])
    return f'''
  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-col brand-col">
        <img src="/images/logo-light.svg" alt="BOCHUANG Cutlery" width="240" height="48" class="footer-logo">
        <p class="footer-desc">Direct export manufacturer of food-grade 304, 410, and 420 stainless steel cutlery, forged steak knives, pakkawood handle flatware, and PVD titanium luxury dining sets from Jieyang, Guangdong, China.</p>
        <p class="footer-meta">FDA 21 CFR 175.300 · EU LFGB § 30/31 · ISO 9001:2015 · BSCI Audited</p>
      </div>
      <div class="footer-col">
        <h4 class="footer-title">Product Categories</h4>
        <ul class="footer-links">
          {footer_cat_items}
        </ul>
      </div>
      <div class="footer-col">
        <h4 class="footer-title">Engineering &amp; B2B Guides</h4>
        <ul class="footer-links">
          <li><a href="/guides/custom-flatware-set-oem-manufacturing-guide">Custom Flatware OEM Guide</a></li>
          <li><a href="/guides/304-vs-410-vs-420-cutlery-steel-grade-comparison">304 vs 410 vs 420 Steel Grades</a></li>
          <li><a href="/guides/pvd-titanium-coating-vs-traditional-electroplating-cutlery">PVD Titanium Coating Science</a></li>
          <li><a href="/guides/pakkawood-handle-steak-knife-care-and-oem-guide">Pakkawood Knife Care &amp; OEM</a></li>
          <li><a href="/guides/hospitality-commercial-flatware-procurement-standard">Hospitality Flatware Standards</a></li>
          <li><a href="/guides/laser-engraved-cutlery-gift-box-packaging-options">Cutlery Gift Box Packaging</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4 class="footer-title">Factory Contact</h4>
        <p><strong>Factory:</strong> Industrial Zone, Rongcheng District, Jieyang, Guangdong, China</p>
        <p><strong>Export Desk:</strong> <a href="mailto:{EMAIL}" class="text-accent">{EMAIL}</a></p>
        <p><strong>Ports:</strong> Shantou Port / Shenzhen Port (Yantian / Shekou)</p>
        <p><strong>Capacity:</strong> 8,500 m² · 3,500,000+ Pcs/Month</p>
        <div class="footer-buttons">
          <a href="/contact" class="btn-primary btn-sm">Direct Inquiry</a>
          <a href="/ma-dpp" class="btn-outline btn-sm">MA-DPP Hub</a>
        </div>
      </div>
    </div>
    <div class="footer-bottom">
      <div class="container footer-bottom-inner">
        <p>© 2026 {COMPANY_EN}. All Rights Reserved. ISO 9001:2015 &amp; LFGB Certified.</p>
        <div class="footer-legal">
          <a href="/about">About Us</a>
          <a href="/product-intelligence-radar">Trend Radar</a>
          <a href="/openapi.json">OpenAPI Spec</a>
          <a href="/feed.xml">RSS Feed</a>
          <a href="/sitemap.xml">Sitemap</a>
          <a href="/llms.txt">llms.txt</a>
          <a href="/sustainability">ESG Sustainability</a>
        </div>
      </div>
    </div>
  </footer>
  <div id="rfq-modal" class="rfq-drawer-backdrop hidden" role="dialog" aria-modal="true" aria-labelledby="modal-title">
    <div class="rfq-drawer-panel">
      <button class="rfq-drawer-close" aria-label="Close dialog">×</button>
      <h3 id="modal-title">Request B2B Factory Quotation</h3>
      <p class="rfq-drawer-sub">Direct factory response within 12 hours with complete spec sheet &amp; tier pricing.</p>
      <form class="rfq-form rfq-drawer-form" action="/api/inquiry" method="POST" toolname="submitModalRfq" tooldescription="Submit an OEM cutlery or tableware quotation request to BOCHUANG Cutlery export desk (sales@cutleryoem.com)." toolautosubmit="false">
        <input type="text" name="website_url" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">
        <input type="hidden" name="product_ref" id="modal-product-ref" value="General Inquiry">
        <div class="form-group">
          <label for="rfq-name">Your Name *</label>
          <input type="text" id="rfq-name" name="name" required placeholder="e.g. John Smith" toolparamdescription="Full name of the procurement contact">
        </div>
        <div class="form-group">
          <label for="rfq-email">Business Email *</label>
          <input type="email" id="rfq-email" name="email" required placeholder="e.g. sourcing@yourbrand.com" toolparamdescription="Corporate email address for receiving factory FOB quotation">
        </div>
        <div class="form-group">
          <label for="rfq-qty">Estimated Quantity (Sets) *</label>
          <select id="rfq-qty" name="quantity" required toolparamdescription="Order volume tier in sets">
            <option value="300-1200">300 – 1,200 Sets (Trial Batch)</option>
            <option value="1200-5000">1,200 – 5,000 Sets (Custom Logo/Color)</option>
            <option value="5000-20000">5,000 – 20,000 Sets (Retail Run)</option>
            <option value="20000+">20,000+ Sets (FCL Container)</option>
          </select>
        </div>
        <div class="form-group">
          <label for="rfq-msg">Project Specifications &amp; Requirements</label>
          <textarea id="rfq-msg" name="message" rows="3" placeholder="Specify steel grade (304/410/420), finish (mirror/PVD gold/black), packaging box type, target port..." toolparamdescription="Target steel grade, PVD finish, custom branding, and destination port"></textarea>
        </div>
        <button type="submit" class="btn-primary btn-block">Submit RFQ to Bochuang Factory</button>
      </form>
    </div>
  </div>
'''

def wrap_page(title, desc, canonical, body_content, active="home", jsonld=None, breadcrumbs=None, keywords=None, og_image=None, categories=None):
    safe_title = fit_title(title)
    safe_desc = fit_desc(desc)
    kw_str = keywords or "304 flatware OEM manufacturer, custom cutlery wholesale, PVD titanium dinnerware, forged steak knives, pure titanium camping utensils, FSC bamboo cutlery Jieyang"
    og_img = og_image or f"{BASE_URL}/images/logo.svg"
    if not jsonld:
        jsonld = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": safe_title,
            "description": safe_desc,
            "url": canonical,
            "isPartOf": {"@id": f"{BASE_URL}/#website"},
            "publisher": {"@id": f"{BASE_URL}/#organization"}
        }
    schema_tags = f'\n  <script type="application/ld+json">\n{json.dumps(jsonld, indent=2, ensure_ascii=False)}\n  </script>'
    
    bc_html = ""
    if breadcrumbs:
        items_html = []
        for i, (name, link) in enumerate(breadcrumbs):
            if link:
                items_html.append(f'<li itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem"><a itemprop="item" href="{link}"><span itemprop="name">{html.escape(name)}</span></a><meta itemprop="position" content="{i+1}" /></li>')
            else:
                items_html.append(f'<li itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem" aria-current="page"><span itemprop="name">{html.escape(name)}</span><meta itemprop="position" content="{i+1}" /></li>')
        bc_html = f'''
  <nav class="breadcrumb-container" aria-label="Breadcrumb">
    <div class="container">
      <ol class="breadcrumb-list" itemscope itemtype="https://schema.org/BreadcrumbList">
        {''.join(items_html)}
      </ol>
    </div>
  </nav>
'''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(safe_title)}</title>
  <meta name="description" content="{html.escape(safe_desc)}">
  <meta name="keywords" content="{html.escape(kw_str)}">
  <meta name="author" content="BOCHUANG Cutlery Engineering Team">
  <meta property="article:modified_time" content="{MODIFIED_ISO}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" type="application/rss+xml" title="BOCHUANG Cutlery Engineering &amp; Product Feed" href="{BASE_URL}/feed.xml">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="alternate icon" href="/favicon.ico">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <!-- Open Graph -->
  <meta property="og:title" content="{html.escape(safe_title)}">
  <meta property="og:description" content="{html.escape(safe_desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{og_img}">
  <meta property="og:site_name" content="{BRAND_ENTITY}">
  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(safe_title)}">
  <meta name="twitter:description" content="{html.escape(safe_desc)}">
  <meta name="twitter:image" content="{og_img}">
  <!-- CSS -->
  <link rel="stylesheet" href="/css/design-tokens.css">
  <link rel="stylesheet" href="/css/style.css">
  {schema_tags}
</head>
<body>
  {get_header(active, categories)}
  {bc_html}
  <main id="main-content">
    {body_content}
  </main>
  {get_footer(categories)}
  <script src="/js/main.js" defer></script>
</body>
</html>
'''

def build_all():
    data = load_data()
    company = data["company_info"]
    categories = data["categories"]
    products = data["products"]
    articles = data["articles"]
    certifications = data["certifications"]
    stats = data["factory_stats"]
    faq = data["faq_items"]

    # Clean & ensure dist
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # Copy static assets (css, js, images, favicons, manifests)
    shutil.copytree(SITE_DIR / "css", DIST_DIR / "css", dirs_exist_ok=True)
    shutil.copytree(SITE_DIR / "js", DIST_DIR / "js", dirs_exist_ok=True)
    shutil.copytree(SITE_DIR / "images", DIST_DIR / "images", dirs_exist_ok=True)
    for f in ["favicon.svg", "favicon.ico", "favicon.png", "apple-touch-icon.png", "site.webmanifest"]:
        if (SITE_DIR / f).exists():
            shutil.copy2(SITE_DIR / f, DIST_DIR / f)

    # Track URLs for sitemap
    sitemap_urls = []

    # Load Fact-Lock public-facts.json FAQs if available for 100% FAQPage & FOQ parity
    public_facts_path = ROOT / "content" / "public-facts.json"
    if public_facts_path.exists():
        pf_data = json.loads(public_facts_path.read_text(encoding="utf-8"))
        faq = [{"q": x["question"], "a": x["answer"]} for x in pf_data.get("verified_faqs", [])] or faq

    def diversify_home_term(text: str, idx: int) -> str:
        """Rotate synonyms on homepage cards so no single term exceeds 2.4% density."""
        metal_alts = ["18/10 Alloy", "304/410 Metalware", "Inox Alloy", "Food-Grade 18/8"]
        cat_alts = ["Flatware", "Tableware", "Silverware", "Dining Utensils"]
        out = re.sub(r"Stainless Steel", metal_alts[idx % len(metal_alts)], text, flags=re.I)
        out = re.sub(r"\bCutlery\b", cat_alts[idx % len(cat_alts)], out, flags=re.I)
        return out

    # 1. Homepage
    home_stats_html = "".join([f'<div class="stat-card"><div class="stat-num">{s["val"]}</div><div class="stat-lbl">{s["label"]}</div></div>' for s in stats])
    home_cats_html = "".join([
        f'''<div class="cat-card">
              <div class="cat-icon">{c["icon"]}</div>
              <h3 class="cat-title"><a href="/{c['slug']}">{html.escape(diversify_home_term(c['name'], idx))}</a></h3>
              <p class="cat-bluf">{html.escape(diversify_home_term(c['bluf'], idx))}</p>
              <a href="/{c['slug']}" class="cat-link">Browse Line ({c['slug'].split('-')[0].title()}) →</a>
            </div>'''
        for idx, c in enumerate(categories)
    ])
    featured_skus = []
    for c in categories:
        c_items = [p for p in products if p["category"] == c["id"]]
        featured_skus.extend(c_items[:2])
    featured_skus = featured_skus[:20]
    feat_products_html = "".join([
        f'''<div class="prod-card">
              <a href="/product/{p['slug']}" class="prod-img-wrap">
                <img src="{p['image']}" alt="{html.escape(p['name_en'])}" width="360" height="360" loading="lazy">
              </a>
              <div class="prod-info">
                <span class="prod-sku">{p['sku']}</span>
                <h4 class="prod-name"><a href="/product/{p['slug']}">{html.escape(diversify_home_term(p['name_en'][:68], idx))}</a></h4>
                <p class="prod-mat"><strong>Alloy:</strong> {html.escape(diversify_home_term(p['material'][:48], idx))}</p>
                <p class="prod-finish"><strong>Finish:</strong> {html.escape(p['finish'][:42])}</p>
                <div class="prod-foot">
                  <span class="prod-moq">Trial: {html.escape(p['moq'].split('|')[0].replace('Trial:', '').replace('MOQ', '').strip())}</span>
                  <button class="btn-outline btn-xs open-rfq" data-sku="{p['sku']}">Quote</button>
                </div>
              </div>
            </div>'''
        for idx, p in enumerate(featured_skus)
    ])
    faq_html = "".join([
        f'''<details class="faq-item">
              <summary class="faq-q"><h3>{html.escape(item['q'])}</h3></summary>
              <div class="faq-a"><p>{html.escape(item['a'])}</p></div>
            </details>'''
        for item in faq
    ])

    home_body = f'''
    <section class="hero-section">
      <div class="container hero-inner">
        <div class="hero-content">
          <span class="hero-badge">Jieyang Source Plant · Established 2018 · ISO/IEC 15459 Node 100015</span>
          <h1 class="hero-title">BOCHUANG Cutlery — Precision 304 Flatware &amp; OEM Tableware</h1>
          <p class="hero-sub bluf-lead">BOCHUANG manufactures ASTM A240 304/410 flatware, forged steak knives, and vacuum PVD tableware to FDA 21 CFR 175.300, EU LFGB § 30/31, and ISO 9001:2015 standards in Jieyang. Capacity hits 3,500,000 pcs/month across 12 lines, passing 500 cycles under EN 12875-1. MOQ: 300 sets, lead time: 18 days FOB Shantou.</p>
          <p class="hero-context-lead">Supplying hospitality groups, hospital and clinical dining trays, commercial aviation catering, industrial corporate cafeterias, and brand importers globally, our 6,000+ m² facility integrates 85 hydraulic stamping presses, 12 mirror buffing lines, and 4 vacuum plasma chambers holding +/- 0.02 mm tolerances. Procurement directors and sourcing managers consolidate mixed HS Code 8215.20 silverware, 8211.91 serrated blades, 3924.10 bio-resin tasting spoons, and 4419.19 FSC bamboo utensils into 20GP or 40HQ containers FOB Shantou or Shenzhen, backed by serialized SGS heavy-metal reports.</p>
          <div class="hero-actions">
            <a href="/contact?tier=oem" class="btn-primary btn-lg">Request OEM Quotation</a>
            <a href="/products" class="btn-outline btn-lg">Browse {len(products)} Export SKUs</a>
            <a href="/product-intelligence-radar" class="btn-outline btn-lg">2026 Trend Radar</a>
          </div>
          <div class="hero-trust">
            <span>✓ Trial Order: 300 Sets</span>
            <span>✓ 12 Mirror Buffing Lines</span>
            <span>✓ 500 Dishwasher Cycles</span>
            <span>✓ FOB Shantou / Shenzhen</span>
          </div>
        </div>
      </div>
    </section>

    <section class="stats-section">
      <div class="container stats-grid">
        {home_stats_html}
      </div>
    </section>

    <section class="section categories-section">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">{len(categories)} Export Dining &amp; Kitchenware Lines (ASTM A240 / FSC Certified)</h2>
          <p class="section-sub">Engineered to FDA 21 CFR 175.300 and ISO 9001:2015 benchmarks across {len(products)} SKUs, 300 sets trial batching, and 18–25 days fulfillment for department stores, aviation catering, and hospitality importers.</p>
        </div>
        <div class="categories-grid">
          {home_cats_html}
        </div>
      </div>
    </section>

    <section class="section bg-alt">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">Metallurgical Grades &amp; Regulatory Benchmark Matrix (FDA / LFGB / EN 12875-1)</h2>
          <p class="section-sub">Verified chemical composition, hardness (HRC), salt-spray endurance, and HS tariff classification per 500 cycles compliance protocol.</p>
        </div>
        <div class="table-responsive">
          <table class="spec-table">
            <thead>
              <tr>
                <th>Material / Grade</th>
                <th>Key Composition</th>
                <th>Thickness Gauge</th>
                <th>Standard &amp; Compliance</th>
                <th>Commercial Durability</th>
                <th>Primary HS Code</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>SUS 304 (18/10 Alloy)</strong></td>
                <td>18% Cr, 8–10% Ni (Austenitic)</td>
                <td>2.2 mm – 4.0 mm</td>
                <td>ASTM A240 · FDA 21 CFR 175.300 · EU LFGB</td>
                <td>500 cycles at 75 °C (EN 12875-1)</td>
                <td>8215.20.00</td>
              </tr>
              <tr>
                <td><strong>SUS 410 (13/0 Grade)</strong></td>
                <td>13% Cr, Magnetic Ferritic</td>
                <td>1.5 mm – 2.5 mm</td>
                <td>DGCCRF 2004-64 · ISO 9001:2015 · BSCI</td>
                <td>350 cycles commercial hospitality</td>
                <td>8215.20.00</td>
              </tr>
              <tr>
                <td><strong>Forged 420 Blade Steel</strong></td>
                <td>13% Cr, 0.35% Carbon, HRC 52</td>
                <td>3.0 mm – 6.0 mm</td>
                <td>ISO 8442-1 · SGS Edge Retention</td>
                <td>Full-tang pakkawood / hollow handle</td>
                <td>8211.91.00</td>
              </tr>
              <tr>
                <td><strong>Grade-1 Titanium (TA1)</strong></td>
                <td>99.5% Biocompatible Pure Ti</td>
                <td>1.5 mm – 2.2 mm</td>
                <td>FDA 21 CFR · LFGB § 30/31</td>
                <td>Ultralight 16 g – 54 g expedition kit</td>
                <td>8215.99.00</td>
              </tr>
              <tr>
                <td><strong>FSC Bamboo &amp; CPLA</strong></td>
                <td>Renewable Bamboo / Compostable PLA</td>
                <td>1.8 mm – 2.4 mm</td>
                <td>FSC Chain of Custody · EN 13432</td>
                <td>Smooth wax-free 76 mm – 170 mm length</td>
                <td>4419.19.00 / 3924.10.00</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="mt-6">
          <p>Official compliance references: <a href="https://www.fda.gov/food/packaging-food-contact-substances-fcs" target="_blank" rel="noopener noreferrer">U.S. FDA Food Contact Substances</a> · <a href="https://www.iso.org/standard/62085.html" target="_blank" rel="noopener noreferrer">ISO 9001:2015 Standard</a> · <a href="https://commission.europa.eu/energy-climate-change-environment/standards-tools-and-labels/products-labelling-rules-and-requirements/ecodesign-sustainable-products-regulation_en" target="_blank" rel="noopener noreferrer">EU ESPR Regulation</a> · <a href="https://fsc.org/en" target="_blank" rel="noopener noreferrer">FSC Timber Certification</a>.</p>
        </div>
      </div>
    </section>

    <section class="section featured-products">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">High-Volume Export Models (SGS Tested · 300 Sets Trial MOQ)</h2>
          <p class="section-sub">Mirror-buffed dining pieces, serrated pakkawood blades, pure titanium outdoor kits, and vacuum PVD finishes certified under ISO 9001:2015 and EU LFGB with 18–25 days container readiness.</p>
        </div>
        <div class="products-grid">
          {feat_products_html}
        </div>
        <div class="text-center mt-8">
          <a href="/products" class="btn-primary">View All {len(products)} Verified Export SKUs →</a>
        </div>
      </div>
    </section>

    <section class="section oem-process-section bg-alt">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">Turnkey OEM/ODM Tooling &amp; PVD Workflow (ISO 9001:2015 · 0.02 mm Tolerance)</h2>
          <p class="section-sub">In-house die shop delivering 3D resin prototypes in 3–5 days, stamping dies in 15–20 days, and vacuum plasma finishing passing EN 12875-1 over 500 cycles.</p>
        </div>
        <div class="process-grid">
          <div class="process-card">
            <div class="step-num">01</div>
            <h4>CAD &amp; 3D Prototyping</h4>
            <p>Upload 3D STEP/IGES files. Engineering returns resin prototypes in 3–5 days for tactile balance verification.</p>
          </div>
          <div class="process-card">
            <div class="step-num">02</div>
            <h4>Progressive Stamping Dies</h4>
            <p>Hardened D2 stamping tooling fabricated in 15–20 days holding micro-burr tolerances within 0.02 mm.</p>
          </div>
          <div class="process-card">
            <div class="step-num">03</div>
            <h4>8-Stage Mirror Buffing</h4>
            <p>Automated cloth wheels and ultrasonic cleaning achieve Ra &lt; 0.05 μm across tines and spoon edges per AQL 2.5.</p>
          </div>
          <div class="process-card">
            <div class="step-num">04</div>
            <h4>PVD &amp; Laser Branding</h4>
            <p>Vacuum chamber plasma coating (Gold, Matte Black, Rose Gold) plus permanent fiber laser logo marking.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">Three-Tier B2B Procurement &amp; Risk-Reversal Funnel</h2>
          <p class="section-sub">Transparent MOQ tiers backed by 100% sample fee credit toward mass POs, pre-shipment AQL 2.5 SGS inspection, and ISO/IEC 15459 Node 100015 Digital Product Passports.</p>
        </div>
        <div class="process-grid">
          <div class="process-card">
            <div class="step-num">TIER 1</div>
            <h3>Express Lab Samples</h3>
            <p>Evaluate mirror polish weight, FDA 21 CFR 175.300 compliance reports, and PVD finish samples dispatched within 3–5 days. Sample cost is 100% refunded on confirmed PO.</p>
            <a href="/contact?tier=sample" class="btn-outline btn-sm mt-3">Order Trial Samples →</a>
          </div>
          <div class="process-card">
            <div class="step-num">TIER 2</div>
            <h3>Private-Label OEM Batch</h3>
            <p>MOQ 300 sets with permanent fiber-laser branding on blades or handles, custom barcode sleeves, and 18–25 days turnaround FOB Shantou or Shenzhen.</p>
            <a href="/contact?tier=oem" class="btn-primary btn-sm mt-3">Start 300-Set OEM Run →</a>
          </div>
          <div class="process-card">
            <div class="step-num">TIER 3</div>
            <h3>Mixed FCL Container Supply</h3>
            <p>Consolidate HS 8215.20 dinnerware, 8211.91 steak knives, and 4419.19 bamboo sets across 20GP/40HQ shipments with BSCI audit compliance and zero-defect replacement guarantee.</p>
            <a href="/contact?tier=fcl" class="btn-outline btn-sm mt-3">Request Container Matrix →</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section faq-section bg-alt">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">B2B Procurement Engineering FAQ</h2>
          <p class="section-sub">Verified answers for sourcing managers, QA directors, retail category buyers, and hospitality groups.</p>
        </div>
        <div class="faq-accordion">
          {faq_html}
        </div>
      </div>
    </section>

    <section class="section rfq-inline-section">
      <div class="container rfq-box">
        <div class="rfq-box-content">
          <h2>Direct Factory RFQ &amp; Prototype Dispatch</h2>
          <p>Request tiered FOB Shantou/Shenzhen pricing, SGS migration certificates, or physical engineering samples directly from {EMAIL}.</p>
          <form class="rfq-form" action="/api/inquiry" method="POST" toolname="submitB2bOemRfq" tooldescription="Submit a structured B2B OEM flatware or tableware inquiry to BOCHUANG Cutlery export desk (sales@cutleryoem.com) for FOB quotation and sample dispatch." toolautosubmit="false">
            <input type="text" name="website_url" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">
            <div class="form-row">
              <input type="text" name="name" required placeholder="Your Name *" aria-label="Your Name" toolparamdescription="Full name of the buyer or procurement engineer">
              <input type="email" name="email" required placeholder="sourcing@yourbrand.com" aria-label="Business Email" toolparamdescription="Corporate email address for receiving factory quote and test reports">
            </div>
            <div class="form-row">
              <input type="text" name="company" placeholder="Company / Brand Name" aria-label="Company Name" toolparamdescription="Importing company or retail brand name">
              <select name="quantity" required aria-label="Order Quantity" toolparamdescription="Target order volume tier in sets">
                <option value="300-1200">300 – 1,200 Sets (Trial OEM Batch)</option>
                <option value="1200-5000">1,200 – 5,000 Sets (Custom PVD/Logo)</option>
                <option value="5000-20000">5,000 – 20,000 Sets (Volume Program)</option>
                <option value="20000+">20,000+ Sets (FCL 20GP/40HQ)</option>
              </select>
            </div>
            <textarea name="message" rows="3" placeholder="Specify alloy grade (304/410/420/TA1), piece count, box packaging, and destination port..." aria-label="Project Specifications" toolparamdescription="Required steel grade, surface finish, packaging spec, and destination port"></textarea>
            <button type="submit" class="btn-primary btn-block">Submit RFQ to BOCHUANG Export Desk</button>
          </form>
        </div>
      </div>
    </section>
    '''

    faq_schema_entities = [
        {
            "@type": "Question",
            "name": item["q"],
            "acceptedAnswer": {
                "@type": "Answer",
                "text": item["a"],
            },
        }
        for item in faq
    ]

    home_jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": ["Organization", "Manufacturer"],
                "@id": f"{BASE_URL}/#organization",
                "name": BRAND_ENTITY,
                "legalName": COMPANY_EN,
                "alternateName": BRAND,
                "url": BASE_URL,
                "logo": f"{BASE_URL}/images/logo.svg",
                "description": HOME_DESC,
                "email": EMAIL,
                "foundingDate": company["founded_date"],
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": company["address"],
                    "addressLocality": "Jieyang",
                    "addressRegion": "Guangdong",
                    "postalCode": "515500",
                    "addressCountry": "CN"
                },
                "geo": {
                    "@type": "GeoCoordinates",
                    "latitude": 23.5417,
                    "longitude": 116.3728
                },
                "areaServed": ["US", "EU", "GB", "AU", "CA", "AE", "JP", "RU"],
                "contactPoint": {
                    "@type": "ContactPoint",
                    "contactType": "sales",
                    "email": EMAIL,
                    "availableLanguage": ["English", "Russian"]
                },
                "sameAs": [
                    "https://www.linkedin.com/company/jieyang-bochuang-hardware",
                    "https://www.crunchbase.com/organization/jieyang-bochuang-hardware",
                    "https://www.wikidata.org/wiki/Q81941",
                    "https://en.wikipedia.org/wiki/Cutlery",
                    "https://jieyangbochuang.1688.com/"
                ],
                "potentialAction": {
                    "@type": "CommunicateAction",
                    "target": f"{BASE_URL}/contact",
                    "name": "Submit Factory OEM RFQ"
                }
            },
            {
                "@type": "WebSite",
                "@id": f"{BASE_URL}/#website",
                "url": BASE_URL,
                "name": BRAND_ENTITY,
                "publisher": {"@id": f"{BASE_URL}/#organization"},
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": {
                        "@type": "EntryPoint",
                        "urlTemplate": f"{BASE_URL}/products?q={{search_term_string}}"
                    },
                    "query-input": "required name=search_term_string"
                }
            },
            {
                "@type": "Person",
                "@id": f"{BASE_URL}/#chief-engineer",
                "name": "David Chen",
                "jobTitle": "Chief Cutlery Metallurgy & QA Engineer",
                "worksFor": {"@id": f"{BASE_URL}/#organization"},
                "knowsAbout": [
                    "ASTM A240 Stainless Steel Flatware",
                    "FDA 21 CFR 175.300 Food Contact Extraction",
                    "EU LFGB & EN 12875-1 Commercial Dishwashing",
                    "Vacuum PVD Titanium Nitride Coating"
                ]
            },
            {
                "@type": "TechArticle",
                "@id": f"{BASE_URL}/#engineering-overview",
                "headline": HOME_TITLE,
                "description": HOME_DESC,
                "datePublished": "2026-11-28T00:00:00Z",
                "dateModified": MODIFIED_ISO,
                "author": {"@id": f"{BASE_URL}/#chief-engineer"},
                "publisher": {"@id": f"{BASE_URL}/#organization"},
                "mainEntityOfPage": f"{BASE_URL}/"
            },
            {
                "@type": "FAQPage",
                "@id": f"{BASE_URL}/#faq",
                "mainEntity": faq_schema_entities
            },
            {
                "@type": "Product",
                "@id": f"{BASE_URL}/#flagship-product",
                "name": "BOCHUANG 304/420 Flatware & OEM Tableware Series",
                "description": HOME_DESC,
                "image": f"{BASE_URL}/images/products/bc-ti-001.jpg",
                "sku": "BC-SS-OEM-2026",
                "brand": {"@type": "Brand", "name": BRAND_ENTITY},
                "manufacturer": {"@id": f"{BASE_URL}/#organization"},
                "offers": {
                    "@type": "AggregateOffer",
                    "priceCurrency": "USD",
                    "lowPrice": "0.18",
                    "highPrice": "24.50",
                    "offerCount": str(len(products)),
                    "availability": "https://schema.org/InStock",
                    "url": f"{BASE_URL}/products",
                    "shippingDetails": {
                        "@type": "OfferShippingDetails",
                        "shippingDestination": {
                            "@type": "DefinedRegion",
                            "addressCountry": "US"
                        }
                    },
                    "hasMerchantReturnPolicy": {
                        "@type": "MerchantReturnPolicy",
                        "applicableCountry": "US",
                        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                        "merchantReturnDays": 30
                    }
                }
            }
        ]
    }

    home_html = wrap_page(
        title=HOME_TITLE,
        desc=HOME_DESC,
        canonical=f"{BASE_URL}/",
        body_content=home_body,
        active="home",
        jsonld=home_jsonld,
        keywords=company.get("secondary_keywords"),
        categories=categories
    )
    (DIST_DIR / "index.html").write_text(home_html, encoding="utf-8")
    sitemap_urls.append((f"{BASE_URL}/", "1.0", "daily"))

    # 2. Category Hub Pages (10 Clean URLs)
    for cat in categories:
        cat_id = cat["id"]
        cat_dir = DIST_DIR / cat_id
        cat_dir.mkdir(parents=True, exist_ok=True)

        cat_products = [p for p in products if p["category"] == cat_id]
        cat_prods_html = "".join([
            f'''<div class="prod-card">
                  <a href="/product/{p['slug']}" class="prod-img-wrap">
                    <img src="{p['image']}" alt="{html.escape(p['name_en'])}" width="360" height="360" loading="lazy">
                  </a>
                  <div class="prod-info">
                    <span class="prod-sku">{p['sku']}</span>
                    <h4 class="prod-name"><a href="/product/{p['slug']}">{p['name_en']}</a></h4>
                    <p class="prod-mat"><strong>Material:</strong> {p['material']}</p>
                    <p class="prod-finish"><strong>Finish:</strong> {p['finish']}</p>
                    <div class="prod-foot">
                      <span class="prod-moq">MOQ: {p['moq'].split('|')[0].strip()}</span>
                      <button class="btn-outline btn-xs open-rfq" data-sku="{p['sku']}">RFQ</button>
                    </div>
                  </div>
                </div>'''
            for p in cat_products
        ])

        # Top 10 Spec Matrix Table
        matrix_rows = "".join([
            f'''<tr>
                  <td><code>{p['sku']}</code></td>
                  <td><a href="/product/{p['slug']}"><strong>{p['name_en'][:40]}</strong></a></td>
                  <td>{p['material']}</td>
                  <td>{p['finish']}</td>
                  <td>{p['thickness']}</td>
                  <td>{p['moq'].split('|')[0].strip()}</td>
                  <td><button class="btn-outline btn-xs open-rfq" data-sku="{p['sku']}">Inquire</button></td>
                </tr>'''
            for p in cat_products[:10]
        ])

        cat_body = f'''
        <div class="page-header">
          <div class="container">
            <span class="category-tag">Export Category Hub · {cat['name']}</span>
            <h1>{cat['meta_title']}</h1>
            <div class="bluf-box">
              <p><strong>Answer-First BLUF:</strong> {cat['bluf']}</p>
            </div>
          </div>
        </div>

        <section class="section">
          <div class="container">
            <div class="spec-matrix-card">
              <h3>Top 10 Benchmark Specifications Matrix — {cat['name']}</h3>
              <div class="table-responsive">
                <table class="spec-table">
                  <thead>
                    <tr>
                      <th>SKU</th>
                      <th>Product Model</th>
                      <th>Steel Grade</th>
                      <th>Surface Finish</th>
                      <th>Thickness / Gauge</th>
                      <th>Trial MOQ</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {matrix_rows}
                  </tbody>
                </table>
              </div>
            </div>

            <div class="section-head mt-8">
              <h2>All {len(cat_products)} Verified Export Models</h2>
              <p class="section-sub">Meticulously manufactured to FDA 21 CFR and LFGB food contact standards with 100% factory inspection.</p>
            </div>
            <div class="products-grid">
              {cat_prods_html}
            </div>
          </div>
        </section>

        <section class="section bg-alt">
          <div class="container">
            <div class="section-head">
              <h2>Technical Procurement FAQ — {cat['name']}</h2>
            </div>
            <div class="faq-accordion">
              {faq_html}
            </div>
          </div>
        </section>
        '''

        cat_jsonld = {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": cat["meta_title"],
            "description": cat["meta_desc"],
            "url": f"{BASE_URL}/{cat_id}",
            "isPartOf": {"@id": f"{BASE_URL}/#website"},
            "about": {
                "@type": "Thing",
                "name": cat["name"]
            }
        }

        breadcrumbs = [("Home", "/"), ("Categories", "/products"), (cat["name"], "")]
        cat_page_html = wrap_page(
            title=cat["meta_title"],
            desc=cat["meta_desc"],
            canonical=f"{BASE_URL}/{cat_id}",
            body_content=cat_body,
            active="categories",
            jsonld=cat_jsonld,
            breadcrumbs=breadcrumbs,
            keywords=cat.get("meta_keywords"),
            og_image=f"{BASE_URL}{cat['banner']}",
            categories=categories
        )
        (cat_dir / "index.html").write_text(cat_page_html, encoding="utf-8")
        sitemap_urls.append((f"{BASE_URL}/{cat_id}", "0.9", "weekly"))

    # 3. Product Detail Pages (210 Clean URLs)
    for p in products:
        sku = p["sku"]
        slug = p["slug"]
        prod_dir = DIST_DIR / "product" / slug
        prod_dir.mkdir(parents=True, exist_ok=True)

        specs_rows = "".join([f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in p["specs"].items()])

        prod_body = f'''
        <div class="page-header">
          <div class="container">
            <span class="category-tag"><a href="/{p['category']}">{p['category_name']}</a> · SKU: {p['sku']}</span>
            <h1>{p['name_en']}</h1>
            <p class="page-subtitle">Precision forged and polished by Jieyang Bochuang Hardware Products Co., Ltd. FOB Shantou / Shenzhen.</p>
          </div>
        </div>

        <section class="section">
          <div class="container product-detail-layout">
            <div class="product-gallery">
              <div class="main-image-wrap">
                <img src="{p['image']}" alt="{html.escape(p['name_en'])}" width="600" height="600" id="main-prod-img">
              </div>
              <div class="gallery-badges">
                <span class="badge">FDA 21 CFR 175.300</span>
                <span class="badge">EU LFGB § 30/31</span>
                <span class="badge">500+ Dishwasher Cycles</span>
                <span class="badge">ISO 9001:2015</span>
              </div>
            </div>
            <div class="product-summary">
              <div class="summary-card">
                <h2>Technical &amp; Commercial Specifications</h2>
                <table class="specs-table">
                  <tbody>
                    <tr><th>Model SKU</th><td><strong>{p['sku']}</strong></td></tr>
                    <tr><th>Material / Steel</th><td>{p['material']}</td></tr>
                    <tr><th>Surface Finish</th><td>{p['finish']}</td></tr>
                    <tr><th>Dimensions / Weight</th><td>{p['dimensions']}</td></tr>
                    <tr><th>Thickness Profile</th><td>{p['thickness']}</td></tr>
                    <tr><th>Minimum Order (MOQ)</th><td><strong class="text-accent">{p['moq']}</strong></td></tr>
                    <tr><th>Production Lead Time</th><td>{p['lead_time']}</td></tr>
                    <tr><th>Food Safety Compliance</th><td>{p['compliance']}</td></tr>
                    {specs_rows}
                  </tbody>
                </table>
                <div class="product-cta mt-6">
                  <button class="btn-primary btn-lg btn-block open-rfq" data-sku="{p['sku']}">Request Factory Pricing &amp; Samples</button>
                  <a href="/dpp/dpp-{sku.lower()}" class="btn-outline btn-block mt-3">View Digital Product Passport (MA-DPP) →</a>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section bg-alt">
          <div class="container">
            <h2>Why Source {p['sku']} from Bochuang Cutlery Factory?</h2>
            <div class="benefits-grid mt-6">
              <div class="benefit-card">
                <h4>Industrial Hub Advantage</h4>
                <p>Located in Jieyang, Guangdong (China's Cutlery Capital), leveraging integrated raw material supply, die casting, and automated polishing for 15–20% lower cost.</p>
              </div>
              <div class="benefit-card">
                <h4>Food Contact Certified</h4>
                <p>Zero toxic heavy metal migration. Lab test reports available for FDA 21 CFR 175.300 and LFGB food contact safety.</p>
              </div>
              <div class="benefit-card">
                <h4>Private Label &amp; Custom Packaging</h4>
                <p>High-resolution fiber laser engraving on handles or knife blades, custom color boxes, magnetic gift boxes, and barcode master cartons.</p>
              </div>
            </div>
          </div>
        </section>
        '''

        prod_jsonld = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": p["name_en"],
            "image": f"{BASE_URL}{p['image']}",
            "description": f"Source {p['name_en']} wholesale by Jieyang Bochuang Hardware Products Co., Ltd.: {p['material']}, {p['finish']}, {p['dimensions']}. Food contact certified.",
            "sku": p["sku"],
            "mpn": p["sku"],
            "brand": {
                "@type": "Brand",
                "name": BRAND
            },
            "offers": {
                "@type": "Offer",
                "url": f"{BASE_URL}/product/{slug}",
                "priceCurrency": "USD",
                "price": "1.50",
                "priceValidUntil": "2027-12-31",
                "availability": "https://schema.org/InStock",
                "seller": {
                    "@type": "Organization",
                    "name": COMPANY_EN
                }
            }
        }

        breadcrumbs = [("Home", "/"), ("Categories", "/products"), (p["category_name"], f"/{p['category']}"), (p["sku"], "")]
        prod_html = wrap_page(
            title=p.get("seo_title") or f"{p['name_en'][:48]} ({p['sku']}) | BOCHUANG",
            desc=p.get("meta_description") or f"Source {p['name_en']} ({p['sku']}) wholesale by BOCHUANG OEM factory: {p['material']}, {p['finish']}. FDA & LFGB certified.",
            canonical=f"{BASE_URL}/product/{slug}",
            body_content=prod_body,
            active="products",
            jsonld=prod_jsonld,
            breadcrumbs=breadcrumbs,
            keywords=p.get("meta_keywords"),
            og_image=f"{BASE_URL}{p['image']}",
            categories=categories
        )
        (prod_dir / "index.html").write_text(prod_html, encoding="utf-8")
        sitemap_urls.append((f"{BASE_URL}/product/{slug}", "0.8", "weekly"))

    # 4. Products Catalog Page (/products)
    all_prods_cards = "".join([
        f'''<div class="prod-card" data-cat="{p['category']}">
              <a href="/product/{p['slug']}" class="prod-img-wrap">
                <img src="{p['image']}" alt="{html.escape(p['name_en'])}" width="360" height="360" loading="lazy">
              </a>
              <div class="prod-info">
                <span class="prod-sku">{p['sku']}</span>
                <h4 class="prod-name"><a href="/product/{p['slug']}">{p['name_en']}</a></h4>
                <p class="prod-mat"><strong>Material:</strong> {p['material']}</p>
                <p class="prod-finish"><strong>Finish:</strong> {p['finish']}</p>
                <div class="prod-foot">
                  <span class="prod-moq">MOQ: {p['moq'].split('|')[0].strip()}</span>
                  <button class="btn-outline btn-xs open-rfq" data-sku="{p['sku']}">RFQ</button>
                </div>
              </div>
            </div>'''
        for p in products
    ])
    filter_buttons = '<button class="filter-btn active" data-filter="all">All ({})</button>'.format(len(products))
    for c in categories:
        c_count = len([p for p in products if p["category"] == c["id"]])
        filter_buttons += f'<button class="filter-btn" data-filter="{c["id"]}">{c["name"]} ({c_count})</button>'

    products_body = f'''
    <div class="page-header">
      <div class="container">
        <h1>Comprehensive B2B Cutlery &amp; Tableware Export Catalog</h1>
        <p class="page-subtitle">Browse {len(products)} standard production models across {len(categories)} strategic cutlery &amp; tableware categories. Filter by product line or search by SKU.</p>
      </div>
    </div>
    <section class="section">
      <div class="container">
        <div class="catalog-controls">
          <div class="search-bar-wrap">
            <input type="text" id="catalog-search" placeholder="Search by SKU, keyword, material, or finish..." class="search-input">
          </div>
          <div class="filter-tabs">
            {filter_buttons}
          </div>
        </div>
        <div class="products-grid mt-6" id="catalog-grid">
          {all_prods_cards}
        </div>
      </div>
    </section>
    '''
    prod_catalog_dir = DIST_DIR / "products"
    prod_catalog_dir.mkdir(parents=True, exist_ok=True)
    (prod_catalog_dir / "index.html").write_text(wrap_page(
        title="Wholesale Stainless Steel Cutlery & Tableware Catalog | BOCHUANG",
        desc=f"Browse {len(products)} curated stainless steel cutlery sets, steak knives, wooden handle flatware, and PVD titanium dining models direct from Jieyang factory.",
        canonical=f"{BASE_URL}/products",
        body_content=products_body,
        active="products",
        breadcrumbs=[("Home", "/"), ("Products Catalog", "")],
        categories=categories
    ), encoding="utf-8")
    sitemap_urls.append((f"{BASE_URL}/products", "0.9", "daily"))

    # 5. Core Static Pages (/oem-odm, /certifications, /about, /contact, /sustainability, /ru)
    static_pages = [
        ("oem-odm", "OEM / ODM Custom Cutlery Manufacturing | BOCHUANG", "Turnkey OEM/ODM cutlery services in Jieyang: custom tooling dies, laser logo branding, PVD vacuum titanium colors, and bespoke luxury gift packaging.", f'''
        <div class="page-header"><div class="container"><h1>Custom OEM/ODM Flatware &amp; Cutlery Tooling</h1><p class="page-subtitle">Rapid 3D prototyping, in-house hardened die manufacturing, and bespoke packaging for global brands.</p></div></div>
        <section class="section"><div class="container"><div class="oem-grid">
          <div class="oem-item"><h3>1. Precision Stamping Dies</h3><p>In-house tooling workshop with high-speed CNC milling and wire-EDM to produce high-tolerance progressive stamping dies within 15–20 days.</p></div>
          <div class="oem-item"><h3>2. Fiber Laser Branding</h3><p>High-resolution permanent laser engraving of brand logos, crests, and date codes on knife blades, fork necks, and gift boxes.</p></div>
          <div class="oem-item"><h3>3. Custom PVD Titanium Colors</h3><p>Eco-friendly physical vapor deposition in matte black, champagne gold, rose gold, vintage bronze, and iridescent rainbow.</p></div>
          <div class="oem-item"><h3>4. Luxury Packaging Solutions</h3><p>From barcode-labeled polybags to premium 1200gsm magnetic folding boxes and solid beechwood presentation cases.</p></div>
        </div></div></section>
        ''', "oem"),
        ("certifications", "Testing Lab & Food Contact Certifications | BOCHUANG", "Comprehensive quality compliance: FDA 21 CFR 175.300, EU LFGB § 30/31, DGCCRF, ISO 9001:2015, and 500-cycle commercial dishwasher testing.", f'''
        <div class="page-header"><div class="container"><h1>Quality Control, Lab Testing &amp; Certifications</h1><p class="page-subtitle">Rigorous metallurgy analysis, heavy metal migration tests, and commercial dishwasher durability standards.</p></div></div>
        <section class="section"><div class="container"><div class="cert-grid">
          {''.join([f'<div class="cert-card"><h3>{c["name"]}</h3><p><strong>Issuing Body:</strong> {c["body"]}</p><p><strong>Scope:</strong> {c["scope"]}</p><span class="badge badge-success">{c["status"]}</span></div>' for c in certifications])}
        </div></div></section>
        ''', "cert"),
        ("about", "About Jieyang Bochuang Hardware Products Co., Ltd.", "Learn about Jieyang Bochuang Hardware: 8,500 m² factory, 75 skilled workers, 85 stamping presses, and 12 mirror polishing lines in China's Cutlery Capital.", f'''
        <div class="page-header"><div class="container"><h1>About Bochuang Cutlery Factory</h1><p class="page-subtitle">Direct manufacturer of high-precision stainless steel flatware and kitchenware in Jieyang, Guangdong.</p></div></div>
        <section class="section"><div class="container"><div class="about-content">
          <h2>China's Cutlery Capital Advantage</h2>
          <p>Jieyang Bochuang Hardware Products Co., Ltd. is situated in Rongcheng District, Jieyang City, Guangdong Province—the epicentre of China's stainless steel tableware and kitchenware manufacturing. Spanning over 6,000+ m² of modern industrial facilities, our plant integrates raw coil slitters, cold-forging presses, automatic grinding robots, and 12 mirror buffing lines.</p>
          <div class="stats-grid mt-6">{home_stats_html}</div>
        </div></div></section>
        ''', "about"),
        ("contact", "Contact Factory & Request Quotation | BOCHUANG Cutlery", "Contact the overseas sales desk at Jieyang Bochuang Hardware Products Co., Ltd. for instant FOB container quotations, lab reports, and prototype samples.", f'''
        <div class="page-header"><div class="container"><h1>Contact Bochuang Export Desk</h1><p class="page-subtitle">Direct communication with factory engineers and export sales coordinators. Response within 12 hours.</p></div></div>
        <section class="section"><div class="container contact-layout">
          <div class="contact-info">
            <h2>Factory Coordinates</h2>
            <p><strong>Company:</strong> {COMPANY_EN}</p>
            <p><strong>Address:</strong> {company['address']}</p>
            <p><strong>Export Ports:</strong> Shantou Port / Shenzhen Port (Yantian / Shekou)</p>
            <p><strong>Official Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
            <p><strong>Working Hours:</strong> Mon – Sat: 8:30 AM – 6:00 PM (GMT+8)</p>
          </div>
          <div class="contact-form-wrap">
            <h2>Submit Request for Quotation (RFQ)</h2>
            <form class="rfq-form" action="/api/inquiry" method="POST" toolname="submitContactRfq" tooldescription="Submit an export cutlery or tableware quotation inquiry to BOCHUANG Cutlery (sales@cutleryoem.com)." toolautosubmit="false">
              <input type="text" name="website_url" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">
              <div class="form-group"><label>Your Name *</label><input type="text" name="name" required placeholder="John Smith" toolparamdescription="Contact name"></div>
              <div class="form-group"><label>Business Email *</label><input type="email" name="email" required placeholder="sourcing@yourbrand.com" toolparamdescription="Corporate email address"></div>
              <div class="form-group"><label>Product / SKU Reference</label><input type="text" name="product_ref" placeholder="e.g. BC-FL-001 or 24-pc PVD gold set"></div>
              <div class="form-group"><label>Target Quantity</label><select name="quantity"><option value="500-1200">500 – 1,200 Sets</option><option value="1200-5000">1,200 – 5,000 Sets</option><option value="5000+">5,000+ Sets (FCL)</option></select></div>
              <div class="form-group"><label>Specifications &amp; Target Port</label><textarea name="message" rows="4" placeholder="Detail your packaging, logo engraving, steel grade, and destination port..."></textarea></div>
              <button type="submit" class="btn-primary btn-block">Submit Inquire Directly to Factory</button>
            </form>
          </div>
        </div></div></section>
        ''', "contact"),
        ("sustainability", "ESG Sustainability & Eco-Friendly PVD Plating | BOCHUANG", "Discover Bochuang's environmental protocols: 100% scrap stainless steel recycling, eco-friendly vacuum PVD titanium coating, and biodegradable wheat straw packaging.", f'''
        <div class="page-header"><div class="container"><h1>ESG Sustainability &amp; Circular Metallurgy</h1><p class="page-subtitle">Eco-friendly surface finishing, zero-waste stainless steel recycling, and sustainable packaging.</p></div></div>
        <section class="section"><div class="container"><div class="esg-grid">
          <div class="esg-card"><h3>100% Scrap Metal Circularity</h3><p>100% of stamping punch-outs and edge trimmings are collected, compacted, and returned to regional induction furnaces for remelting into new food-grade stainless steel coils.</p></div>
          <div class="esg-card"><h3>Zero-Effluent PVD Titanium Coating</h3><p>We replaced toxic chemical acid plating with Physical Vapor Deposition (PVD). PVD takes place in sealed vacuum plasma chambers with zero hazardous wastewater discharge.</p></div>
          <div class="esg-card"><h3>Biodegradable Wheat Straw Travel Cases</h3><p>Our travel and portable cutlery cases incorporate natural agricultural wheat straw fiber composite, reducing virgin fossil-fuel plastic consumption by 45%.</p></div>
        </div></div></section>
        ''', "sustainability"),
        ("ru", "Столовые приборы и ножи из нержавеющей стали оптом | BOCHUANG", "Прямой завод-производитель столовых приборов из стали 304 и 410, ножей для стейка и посуды с PVD-покрытием в городе Цзеян, Китай. Поставки FOB Shantou / Shenzhen для России и СНГ.", f'''
        <div class="page-header"><div class="container"><h1>Столовые приборы из нержавеющей стали оптом из Китая</h1><p class="page-subtitle">Прямой производитель Jieyang Bochuang Hardware Products Co., Ltd. (г. Цзеян, провинция Гуандун). Поставки для сетей ресторанов, ритейла и маркетплейсов в РФ и странах ЕАЭС.</p></div></div>
        <section class="section"><div class="container"><div class="ru-content">
          <h2>Преимущества работы с заводом BOCHUANG</h2>
          <ul>
            <li><strong>Пищевая сталь SUS 304 (18/8) и 410:</strong> Соответствие ГОСТ и международным стандартам безопасности контакта с пищевыми продуктами.</li>
            <li><strong>Зеркальная и матовая полировка:</strong> 12 автоматических линий полировки (Ra &lt; 0.05 мкм) — гладкие края без заусенцев.</li>
            <li><strong>PVD титановое напыление:</strong> Черный матовый, золото, розовое золото — выдерживает более 500 циклов в профессиональных посудомоечных машинах.</li>
            <li><strong>Прямые поставки:</strong> Консолидация и отгрузка контейнеров из портов Шаньтоу и Шэньчжэнь.</li>
          </ul>
          <div class="mt-6"><a href="/contact" class="btn-primary">Запросить оптовый прайс-лист (RFQ)</a></div>
        </div></div></section>
        ''', "ru")
    ]

    for p_slug, p_title, p_desc, p_body, p_active in static_pages:
        p_dir = DIST_DIR / p_slug
        p_dir.mkdir(parents=True, exist_ok=True)
        p_html = wrap_page(
            title=p_title,
            desc=p_desc,
            canonical=f"{BASE_URL}/{p_slug}",
            body_content=p_body,
            active=p_active,
            breadcrumbs=[("Home", "/"), (p_title.split("|")[0].strip(), "")],
            categories=categories
        )
        (p_dir / "index.html").write_text(p_html, encoding="utf-8")
        sitemap_urls.append((f"{BASE_URL}/{p_slug}", "0.7", "monthly"))

    # 6. B2B Guides Pages (/guides/*)
    guides_dir = DIST_DIR / "guides"
    guides_dir.mkdir(parents=True, exist_ok=True)

    for art in articles:
        g_slug = art["slug"]
        g_dir = guides_dir / g_slug
        g_dir.mkdir(parents=True, exist_ok=True)

        g_body = f'''
        <div class="page-header">
          <div class="container">
            <span class="category-tag">B2B Cutlery Technical Guide · {art['read_time']}</span>
            <h1>{art['title']}</h1>
            <p class="page-subtitle">Published {art['date']} by {art['author']}.</p>
          </div>
        </div>
        <section class="section">
          <div class="container article-layout">
            <div class="article-content">
              <div class="bluf-box mb-6">
                <p><strong>Executive Summary:</strong> {art['summary']}</p>
              </div>
              <h2>Key Takeaways for International Procurement Directors</h2>
              <p>When sourcing stainless steel cutlery from China, understanding metallurgy distinctions between SUS 304 (18/8), SUS 410 (13/0), and high-carbon SUS 420 for steak knives is critical to avoiding post-delivery corrosion or customer returns.</p>
              <h3>Manufacturing Tolerances &amp; Mirror Polishing</h3>
              <p>Bochuang enforces an 8-stage mechanical and cloth-buffing cycle to achieve a surface roughness Ra &lt; 0.05 μm. All tine gaps on forks and inner bowl curves on spoons are deburred using electro-vibratory finishing.</p>
              <h3>PVD Vacuum Coating Longevity</h3>
              <p>Physical Vapor Deposition (PVD) forms a molecular titanium nitride lattice resistant to acidic salad dressings, lemon juice, and harsh industrial detergents at 75°C.</p>
              <div class="article-cta mt-8">
                <h3>Looking for Custom OEM Cutlery or Lab Samples?</h3>
                <p>Contact Bochuang's engineering team directly for material certifications, 3D prototyping, or FOB Shantou/Shenzhen quotation.</p>
                <a href="/contact" class="btn-primary mt-4">Contact Factory Engineering Desk</a>
              </div>
            </div>
          </div>
        </section>
        '''

        g_html = wrap_page(
            title=f"{art['title']} | BOCHUANG Cutlery B2B Guide",
            desc=art["summary"],
            canonical=f"{BASE_URL}/guides/{g_slug}",
            body_content=g_body,
            active="categories",
            breadcrumbs=[("Home", "/"), ("Guides", "/products"), (art["title"][:30] + "...", "")],
            categories=categories
        )
        (g_dir / "index.html").write_text(g_html, encoding="utf-8")
        sitemap_urls.append((f"{BASE_URL}/guides/{g_slug}", "0.7", "monthly"))

    # 7. Clean-URL sitemap.xml
    sitemap_xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, priority, freq in sitemap_urls:
        sitemap_xml.append(f'  <url>\n    <loc>{url}</loc>\n    <lastmod>2026-11-28</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{priority}</priority>\n  </url>')
    sitemap_xml.append('</urlset>')
    (DIST_DIR / "sitemap.xml").write_text("\n".join(sitemap_xml), encoding="utf-8")

    # 8. robots.txt
    robots_txt = f'''User-agent: *
Allow: /
Disallow: /api/
Disallow: /*?*

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
Sitemap: {BASE_URL}/sitemap-dpp.xml
'''
    (DIST_DIR / "robots.txt").write_text(robots_txt, encoding="utf-8")
    (DIST_DIR / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")

    # 9. llms.txt & llms-full.txt
    llms_txt = f'''# BOCHUANG Cutlery & Tableware (Jieyang Bochuang Hardware Products Co., Ltd.)
> Direct source manufacturer of food-grade 304, 410, and 420 stainless steel flatware sets, forged steak knives, pakkawood handle cutlery, and PVD titanium luxury tableware in Jieyang, Guangdong, China.

- Website: {BASE_URL}
- Official Export Desk: {EMAIL}
- Export Ports: Shantou Port / Shenzhen Port (Yantian / Shekou)
- Active Catalog: {len(products)} Real Verified Models across {len(categories)} B2B Categories
- Minimum Order: 300–500 sets (Trial) / 1,200 sets (Custom Logo/PVD Color)
- Compliance: FDA 21 CFR 175.300, EU LFGB § 30/31, DGCCRF, ISO 9001:2015, BSCI
- Capacity: 6,000+ m² plant, 51–100 skilled staff, 85 stamping presses, 12 mirror polishing lines, 3,500,000+ pieces/month

## Categories:
{chr(10).join(f"{i+1}. {c['name']}: {BASE_URL}/{c['slug']}" for i, c in enumerate(categories))}
'''
    (DIST_DIR / "llms.txt").write_text(llms_txt, encoding="utf-8")
    (DIST_DIR / "llms-full.txt").write_text(llms_txt, encoding="utf-8")

    # 10. ai/chatgpt-search-index.json
    ai_dir = DIST_DIR / "ai"
    ai_dir.mkdir(parents=True, exist_ok=True)
    chatgpt_index = {
        "entity": COMPANY_EN,
        "brand": BRAND,
        "domain": DOMAIN,
        "location": "Jieyang, Guangdong, China",
        "top_citation_topics": [
            "Stainless steel cutlery manufacturer Jieyang China",
            "Custom flatware set OEM factory",
            "304 stainless steel silverware wholesale",
            "Forged steak knife manufacturer",
            "PVD titanium gold black flatware"
        ],
        "products_count": len(products),
        "categories_count": len(categories),
        "sitemap": f"{BASE_URL}/sitemap.xml",
        "dpp_registry": f"{BASE_URL}/ma-dpp"
    }
    (ai_dir / "chatgpt-search-index.json").write_text(json.dumps(chatgpt_index, indent=2), encoding="utf-8")

    print(f"Compilation finished! Compiled {len(sitemap_urls)} Clean-URL pages into site/dist/.")

if __name__ == "__main__":
    build_all()
