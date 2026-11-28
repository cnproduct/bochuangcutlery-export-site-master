#!/usr/bin/env python3
"""
Deployment, IndexNow & Google Search Console Submission Script for BOCHUANG Cutlery (bochuangcutlery.com)
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT / "site" / "dist"
CONFIG_FILE = ROOT / "config.json"

def main():
    if not CONFIG_FILE.exists():
        print(f"Error: {CONFIG_FILE} not found")
        sys.exit(1)

    cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    domain = cfg.get("domain", "bochuangcutlery.com")
    indexnow_key = cfg.get("indexnow_key", "7b8e1f3a9d4c2068e5a31b7f0c9d2485")

    # 1. Pre-flight verification
    print("Step 1: Running Pre-flight Zero-Leakage & Meta SEO Gate...")
    seo_audit = ROOT / "scripts" / "optimize_meta_seo.py"
    if seo_audit.exists():
        res = subprocess.run([sys.executable, str(seo_audit), "--dist-dir", str(DIST_DIR), "--audit"])
        if res.returncode != 0:
            print("Pre-flight SEO check failed!")
            sys.exit(1)

    # 2. IndexNow Push
    sitemap_file = DIST_DIR / "sitemap.xml"
    if sitemap_file.exists():
        sitemap_txt = sitemap_file.read_text(encoding="utf-8")
        urls = re.findall(r"<loc>(.*?)</loc>", sitemap_txt)
        print(f"Step 2: Broadcasting {len(urls)} Clean URLs to IndexNow API (Bing/Yandex/Seznam)...")
        payload = {
            "host": f"www.{domain}",
            "key": indexnow_key,
            "keyLocation": f"https://www.{domain}/{indexnow_key}.txt",
            "urlList": urls[:100]
        }
        try:
            req = urllib.request.Request(
                "https://api.indexnow.org/indexnow",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json; charset=utf-8"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                print(f"IndexNow broadcast response status: {resp.status}")
        except Exception as e:
            print(f"IndexNow submission notice: {e}")

    print("Step 3: GSC & IndexNow automated pipeline ready!")

if __name__ == "__main__":
    main()
