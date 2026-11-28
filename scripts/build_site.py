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

DOMAIN = "bochuangcutlery.com"
BASE_URL = f"https://www.{DOMAIN}"
COMPANY_EN = "Jieyang Bochuang Hardware Products Co., Ltd."
COMPANY_ZH = "揭阳市博创五金制品有限公司"
BRAND = "BOCHUANG"
EMAIL = "sales@bochuangcutlery.com"
INDEXNOW_KEY = "7b8e1f3a9d4c2068e5a31b7f0c9d2485"
PORT = "Shantou Port / Shenzhen Port"

def load_data():
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))

def get_header(active_page=""):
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
              <li><a href="/stainless-steel-cutlery-sets">Stainless Steel Cutlery Sets</a></li>
              <li><a href="/steak-knives-fine-dining">Steak Knives &amp; Fine Dining</a></li>
              <li><a href="/vintage-wooden-handle-flatware">Vintage Wooden Handle Cutlery</a></li>
              <li><a href="/modern-curved-ergonomic-cutlery">Modern Curved &amp; Ergonomic</a></li>
              <li><a href="/pvd-titanium-luxury-flatware">PVD Titanium Luxury Color</a></li>
              <li><a href="/travel-camping-portable-cutlery">Travel &amp; Camping Portable</a></li>
              <li><a href="/stainless-steel-chopsticks">Stainless Steel Chopsticks</a></li>
              <li><a href="/commercial-hotel-restaurant-flatware">Commercial Hotel &amp; Restaurant</a></li>
              <li><a href="/kitchen-utensils-dining-gadgets">Kitchen Utensils &amp; Gadgets</a></li>
              <li><a href="/custom-laser-engraved-gift-packaging">Custom Logo &amp; Gift Packaging</a></li>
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

def get_footer():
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
          <li><a href="/stainless-steel-cutlery-sets">Cutlery &amp; Flatware Sets</a></li>
          <li><a href="/steak-knives-fine-dining">Forged Steak Knives</a></li>
          <li><a href="/vintage-wooden-handle-flatware">Pakkawood Handle Cutlery</a></li>
          <li><a href="/pvd-titanium-luxury-flatware">PVD Titanium Black &amp; Gold</a></li>
          <li><a href="/travel-camping-portable-cutlery">Reusable Travel Cutlery</a></li>
          <li><a href="/commercial-hotel-restaurant-flatware">Hospitality Grade Flatware</a></li>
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
          <a href="/sitemap.xml">Sitemap</a>
          <a href="/llms.txt">llms.txt</a>
          <a href="/sustainability">ESG Sustainability</a>
        </div>
      </div>
    </div>
  </footer>
  <div id="rfq-modal" class="modal-overlay hidden" role="dialog" aria-modal="true" aria-labelledby="modal-title">
    <div class="modal-container">
      <button class="modal-close" aria-label="Close modal">×</button>
      <h3 id="modal-title">Request B2B Factory Quotation</h3>
      <p class="modal-sub">Direct factory response within 12 hours with complete spec sheet &amp; tier pricing.</p>
      <form class="rfq-form modal-form" action="/api/inquiry" method="POST">
        <input type="text" name="website_url" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">
        <input type="hidden" name="product_ref" id="modal-product-ref" value="General Inquiry">
        <div class="form-group">
          <label for="rfq-name">Your Name *</label>
          <input type="text" id="rfq-name" name="name" required placeholder="e.g. John Smith">
        </div>
        <div class="form-group">
          <label for="rfq-email">Business Email *</label>
          <input type="email" id="rfq-email" name="email" required placeholder="e.g. buyer@company.com">
        </div>
        <div class="form-group">
          <label for="rfq-qty">Estimated Quantity (Sets) *</label>
          <select id="rfq-qty" name="quantity" required>
            <option value="500-1200">500 – 1,200 Sets (Trial Batch)</option>
            <option value="1200-5000">1,200 – 5,000 Sets (Custom Logo/Color)</option>
            <option value="5000-20000">5,000 – 20,000 Sets (Retail Run)</option>
            <option value="20000+">20,000+ Sets (FCL Container)</option>
          </select>
        </div>
        <div class="form-group">
          <label for="rfq-msg">Project Specifications &amp; Requirements</label>
          <textarea id="rfq-msg" name="message" rows="3" placeholder="Specify steel grade (304/410), finish (mirror/PVD gold/black), packaging box type, target port..."></textarea>
        </div>
        <button type="submit" class="btn-primary btn-block">Submit RFQ to Bochuang Factory</button>
      </form>
    </div>
  </div>
'''

def wrap_page(title, desc, canonical, body_content, active="home", jsonld=None, breadcrumbs=None):
    schema_tags = ""
    if jsonld:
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
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="keywords" content="stainless steel cutlery manufacturer, custom flatware set OEM, 304 stainless steel silverware wholesale, steak knives factory, PVD gold flatware, Jieyang tableware China">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="alternate icon" href="/favicon.ico">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <!-- Open Graph -->
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{BASE_URL}/images/logo.svg">
  <meta property="og:site_name" content="BOCHUANG Cutlery">
  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{BASE_URL}/images/logo.svg">
  <!-- CSS -->
  <link rel="stylesheet" href="/css/design-tokens.css">
  <link rel="stylesheet" href="/css/style.css">
  {schema_tags}
</head>
<body>
  {get_header(active)}
  {bc_html}
  <main id="main-content">
    {body_content}
  </main>
  {get_footer()}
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

    # 1. Homepage
    home_stats_html = "".join([f'<div class="stat-card"><div class="stat-num">{s["val"]}</div><div class="stat-lbl">{s["label"]}</div></div>' for s in stats])
    home_cats_html = "".join([
        f'''<div class="cat-card">
              <div class="cat-icon">{c["icon"]}</div>
              <h3 class="cat-title"><a href="/{c['slug']}">{c['name']}</a></h3>
              <p class="cat-bluf">{c['bluf']}</p>
              <a href="/{c['slug']}" class="cat-link">Explore {c['name']} →</a>
            </div>'''
        for c in categories
    ])
    featured_skus = products[:12]
    feat_products_html = "".join([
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
        for p in featured_skus
    ])
    faq_html = "".join([
        f'''<details class="faq-item">
              <summary class="faq-q"><strong>{item['q']}</strong></summary>
              <div class="faq-a"><p>{item['a']}</p></div>
            </details>'''
        for item in faq
    ])

    home_body = f'''
    <section class="hero-section">
      <div class="container hero-inner">
        <div class="hero-content">
          <span class="hero-badge">Direct Jieyang Source Factory · China Cutlery Capital</span>
          <h1 class="hero-title">Precision Forged Stainless Steel Cutlery &amp; Luxury Flatware OEM/ODM</h1>
          <p class="hero-sub">Direct B2B manufacturer specializing in SUS 304 &amp; 410 flatware sets, forged 420 steak knives, pakkawood handle cutlery, and PVD titanium luxury dining ware. Certified FDA 21 CFR 175.300 and EU LFGB compliant.</p>
          <div class="hero-actions">
            <a href="/contact" class="btn-primary btn-lg">Request Factory Quotation</a>
            <a href="/products" class="btn-outline btn-lg">Browse 210+ Curated SKUs</a>
          </div>
          <div class="hero-trust">
            <span>✓ 500-Set Trial MOQ</span>
            <span>✓ 12 Automated Polishing Lines</span>
            <span>✓ 500+ Dishwasher Cycles</span>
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
          <h2 class="section-title">10 Strategic Stainless Steel Cutlery Categories</h2>
          <p class="section-sub">Engineered for retail chains, department stores, HORECA hospitality, and private label DTC brands.</p>
        </div>
        <div class="categories-grid">
          {home_cats_html}
        </div>
      </div>
    </section>

    <section class="section featured-products">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">Featured High-Volume Cutlery &amp; Tableware SKUs</h2>
          <p class="section-sub">Explore popular mirror polish, forged steak knives, and PVD titanium color dinnerware.</p>
        </div>
        <div class="products-grid">
          {feat_products_html}
        </div>
        <div class="text-center mt-8">
          <a href="/products" class="btn-primary">View Full 210-SKU Export Catalog →</a>
        </div>
      </div>
    </section>

    <section class="section oem-process-section bg-alt">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">Turnkey OEM/ODM Engineering Workflow</h2>
          <p class="section-sub">From 3D concept CAD drawings to custom stamped dies and mass shipment.</p>
        </div>
        <div class="process-grid">
          <div class="process-card">
            <div class="step-num">01</div>
            <h4>CAD &amp; 3D Prototyping</h4>
            <p>Upload 3D STEP/IGES files. We return 3D printed resin samples within 3–5 days for tactile heft and balance verification.</p>
          </div>
          <div class="process-card">
            <div class="step-num">02</div>
            <h4>Tooling &amp; Mold Dies</h4>
            <p>In-house hardened steel progressive stamping dies completed in 15–20 days with micro-burr tolerances under 0.02 mm.</p>
          </div>
          <div class="process-card">
            <div class="step-num">03</div>
            <h4>8-Stage Mirror Polishing</h4>
            <p>Mechanical rough, medium, and ultra-fine mirror buffing (Ra &lt; 0.05 μm) ensuring silky edges that never scrape.</p>
          </div>
          <div class="process-card">
            <div class="step-num">04</div>
            <h4>PVD &amp; Laser Branding</h4>
            <p>High-vacuum titanium coating (Black, Gold, Rose Gold) and high-speed fiber laser logo engraving on blades and handles.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section faq-section">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">B2B Cutlery Procurement FAQ</h2>
          <p class="section-sub">Everything wholesale buyers, importers, and hospitality directors need to know.</p>
        </div>
        <div class="faq-accordion">
          {faq_html}
        </div>
      </div>
    </section>

    <section class="section rfq-inline-section">
      <div class="container rfq-box">
        <div class="rfq-box-content">
          <h2>Direct Factory RFQ &amp; Sample Request</h2>
          <p>Get instant FOB Shantou/Shenzhen container pricing, lab testing reports, or arrange express prototype samples.</p>
          <form class="rfq-form" action="/api/inquiry" method="POST">
            <input type="text" name="website_url" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">
            <div class="form-row">
              <input type="text" name="name" required placeholder="Your Name *">
              <input type="email" name="email" required placeholder="Your Business Email *">
            </div>
            <div class="form-row">
              <input type="text" name="company" placeholder="Company / Brand Name">
              <select name="quantity" required>
                <option value="500-1200">500 – 1,200 Sets (Trial MOQ)</option>
                <option value="1200-5000">1,200 – 5,000 Sets (Custom Color/Logo)</option>
                <option value="5000-20000">5,000 – 20,000 Sets (Volume Batch)</option>
                <option value="20000+">20,000+ Sets (FCL 20GP/40HQ)</option>
              </select>
            </div>
            <textarea name="message" rows="3" placeholder="Tell us your steel grade (304/410/420), pieces per set, packaging request, and target port..."></textarea>
            <button type="submit" class="btn-primary btn-block">Submit RFQ to Bochuang Cutlery</button>
          </form>
        </div>
      </div>
    </section>
    '''

    home_jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{BASE_URL}/#organization",
                "name": COMPANY_EN,
                "alternateName": COMPANY_ZH,
                "url": BASE_URL,
                "logo": f"{BASE_URL}/images/logo.svg",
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
                "sameAs": [
                    "https://jieyangbochuang.1688.com/"
                ]
            },
            {
                "@type": "WebSite",
                "@id": f"{BASE_URL}/#website",
                "url": BASE_URL,
                "name": "BOCHUANG Cutlery & Tableware",
                "publisher": {"@id": f"{BASE_URL}/#organization"}
            }
        ]
    }

    home_html = wrap_page(
        title="Stainless Steel Cutlery Manufacturer | Custom Flatware Sets OEM | BOCHUANG",
        desc="Jieyang Bochuang Hardware is a direct Chinese manufacturer of food-grade 304 & 410 stainless steel cutlery sets, forged steak knives, pakkawood flatware & PVD titanium dinnerware. FDA/LFGB certified.",
        canonical=f"{BASE_URL}/",
        body_content=home_body,
        active="home",
        jsonld=home_jsonld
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
            breadcrumbs=breadcrumbs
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
        clean_title = re.sub(r"\s*\[[^\]]+\]\s*$", "", p["name_en"]).strip()
        clean_desc_name = re.sub(r"\s*\[[^\]]+\]\s*$", "", p["name_en"]).strip()
        prod_html = wrap_page(
            title=f"{clean_title[:52]} ({p['sku']}) | BOCHUANG Cutlery",
            desc=f"Source {p['name_en']} ({p['sku']}) wholesale direct from Jieyang Bochuang Hardware factory: {p['material']}, {p['finish']}, {p['thickness']}. FDA & LFGB certified.",
            canonical=f"{BASE_URL}/product/{slug}",
            body_content=prod_body,
            active="products",
            jsonld=prod_jsonld,
            breadcrumbs=breadcrumbs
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
        <p class="page-subtitle">Browse {len(products)} standard production models across 10 strategic cutlery categories. Filter by product line or search by SKU.</p>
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
        breadcrumbs=[("Home", "/"), ("Products Catalog", "")]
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
          <p>Jieyang Bochuang Hardware Products Co., Ltd. is situated in Rongcheng District, Jieyang City, Guangdong Province—the epicentre of China's stainless steel tableware and kitchenware manufacturing. Spanning over 8,500 m² of modern industrial facilities, our plant integrates raw coil slitters, cold-forging presses, automatic grinding robots, and 12 mirror buffing lines.</p>
          <div class="stats-grid mt-6">{home_stats_html}</div>
        </div></div></section>
        ''', "about"),
        ("contact", "Contact Factory & Request Quotation | BOCHUANG Cutlery", "Contact the overseas sales desk at Jieyang Bochuang Hardware Products Co., Ltd. for instant FOB container quotations, lab reports, and prototype samples.", f'''
        <div class="page-header"><div class="container"><h1>Contact Bochuang Export Desk</h1><p class="page-subtitle">Direct communication with factory engineers and export sales coordinators. Response within 12 hours.</p></div></div>
        <section class="section"><div class="container contact-layout">
          <div class="contact-info">
            <h2>Factory Coordinates</h2>
            <p><strong>Company:</strong> {COMPANY_EN} ({COMPANY_ZH})</p>
            <p><strong>Address:</strong> {company['address']}</p>
            <p><strong>Export Ports:</strong> Shantou Port / Shenzhen Port (Yantian / Shekou)</p>
            <p><strong>Official Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
            <p><strong>Working Hours:</strong> Mon – Sat: 8:30 AM – 6:00 PM (GMT+8)</p>
          </div>
          <div class="contact-form-wrap">
            <h2>Submit Request for Quotation (RFQ)</h2>
            <form class="rfq-form" action="/api/inquiry" method="POST">
              <input type="text" name="website_url" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">
              <div class="form-group"><label>Your Name *</label><input type="text" name="name" required placeholder="John Smith"></div>
              <div class="form-group"><label>Business Email *</label><input type="email" name="email" required placeholder="buyer@company.com"></div>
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
            breadcrumbs=[("Home", "/"), (p_title.split("|")[0].strip(), "")]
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
            breadcrumbs=[("Home", "/"), ("Guides", "/products"), (art["title"][:30] + "...", "")]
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

    # 9. llms.txt & llms-full.txt
    llms_txt = f'''# BOCHUANG Cutlery & Tableware (Jieyang Bochuang Hardware Products Co., Ltd.)
> Direct source manufacturer of food-grade 304, 410, and 420 stainless steel flatware sets, forged steak knives, pakkawood handle cutlery, and PVD titanium luxury tableware in Jieyang, Guangdong, China.

- Website: {BASE_URL}
- Official Export Desk: {EMAIL}
- Export Ports: Shantou Port / Shenzhen Port (Yantian / Shekou)
- Active Catalog: 210 Curated Models across 10 B2B Categories
- Minimum Order: 500 sets (Trial) / 1,200 sets (Custom Logo/PVD Color)
- Compliance: FDA 21 CFR 175.300, EU LFGB § 30/31, DGCCRF, ISO 9001:2015, BSCI
- Capacity: 8,500 m² plant, 75 workers, 85 stamping presses, 12 mirror polishing lines, 3,500,000+ pieces/month

## Categories:
1. Stainless Steel Cutlery Sets: {BASE_URL}/stainless-steel-cutlery-sets
2. Forged Steak Knives & Fine Dining: {BASE_URL}/steak-knives-fine-dining
3. Vintage Wooden Handle Flatware: {BASE_URL}/vintage-wooden-handle-flatware
4. Modern Curved & Ergonomic Cutlery: {BASE_URL}/modern-curved-ergonomic-cutlery
5. PVD Titanium Luxury Color Flatware: {BASE_URL}/pvd-titanium-luxury-flatware
6. Travel & Camping Portable Cutlery: {BASE_URL}/travel-camping-portable-cutlery
7. 304 Stainless Steel Chopsticks: {BASE_URL}/stainless-steel-chopsticks
8. Commercial Hotel & Restaurant Flatware: {BASE_URL}/commercial-hotel-restaurant-flatware
9. Kitchen Utensils & Food Gadgets: {BASE_URL}/kitchen-utensils-dining-gadgets
10. Custom Engraved Logo & Gift Packaging: {BASE_URL}/custom-laser-engraved-gift-packaging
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
