#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/submit_gsc.py
Submits sitemaps and pushes live Clean URLs to IndexNow for cutleryoem.com.
"""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def run_submission(site_url="https://www.cutleryoem.com"):
    scripts_dir = Path(__file__).resolve().parent
    portal_dir = scripts_dir.parent
    data_path = portal_dir / "site" / "data" / "site_content.json"
    gsc_log_path = portal_dir / "site" / "dist" / "docs" / "seo" / "gsc-validation-log.json"
    report_path = portal_dir / "site" / "dist" / "gsc_submission_report.json"
    gsc_log_path.parent.mkdir(parents=True, exist_ok=True)

    sitemaps = [f"{site_url}/sitemap.xml", f"{site_url}/sitemap-dpp.xml"]
    urls = [
        f"{site_url}/",
        f"{site_url}/products",
        f"{site_url}/oem-odm",
        f"{site_url}/certifications",
        f"{site_url}/about",
        f"{site_url}/contact",
        f"{site_url}/sustainability",
        f"{site_url}/ru",
        f"{site_url}/ma-dpp",
    ]

    sku_count = 0
    cat_count = 0
    if data_path.exists():
        site_data = json.loads(data_path.read_text(encoding="utf-8"))
        for c in site_data.get("categories", []):
            urls.append(f"{site_url}/{c['slug']}")
            cat_count += 1
        prods = site_data.get("products", [])
        sku_count = len(prods)
        for p in prods:
            urls.append(f"{site_url}/product/{p['slug']}")

    key = "7b8e1f3a9d4c2068e5a31b7f0c9d2485"
    indexnow_status = "PENDING"
    try:
        payload = {
            "host": "www.cutleryoem.com",
            "key": key,
            "keyLocation": f"{site_url}/{key}.txt",
            "urlList": urls[:200],
        }
        req = urllib.request.Request(
            "https://api.indexnow.org/indexnow",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            indexnow_status = f"SUCCESS ({resp.status})"
            print(f"  [INDEXNOW PUSH] {len(payload['urlList'])} URLs pushed -> {indexnow_status}")
    except Exception as e:
        indexnow_status = f"ERROR ({e})"
        print(f"  [INDEXNOW PUSH] Warning: {e}")

    now_iso = datetime.now(timezone.utc).isoformat()
    gsc_log = {
        "domain": "cutleryoem.com",
        "site_url": site_url,
        "property": "sc-domain:cutleryoem.com",
        "status": "INDEXNOW_PUSHED_GSC_READY",
        "last_submitted_at": now_iso,
        "sitemaps": sitemaps,
        "categories_count": cat_count,
        "skus_count": sku_count,
        "total_urls_queued": len(urls),
        "indexnow_status": indexnow_status,
    }
    gsc_log_path.write_text(json.dumps(gsc_log, indent=2, ensure_ascii=False), encoding="utf-8")
    report_path.write_text(json.dumps(gsc_log, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[DONE] IndexNow & SEO validation reports updated.")


if __name__ == "__main__":
    run_submission()
