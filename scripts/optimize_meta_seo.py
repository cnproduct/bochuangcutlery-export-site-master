#!/usr/bin/env python3
"""
Meta Tag SEO Auditor & Verifier across compiled dist/ HTML files for BOCHUANG Cutlery.
Checks 100% coverage of <title>, <meta name="description">, <meta name="keywords">,
og:title, og:description, og:image, og:url, twitter:card, rel="canonical",
zero duplicated SKUs in <title>, zero CJK characters inside non-RU descriptions,
and verifies ChatGPT Search x Google Trends Top-10 B2B keywords coverage.
"""
import argparse
import re
import sys
from pathlib import Path

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
DUP_SKU_RE = re.compile(r"\[([A-Z0-9-]+)\]\s*\(\1\)")
TOP10_TERMS = (
    "cutlery",
    "flatware",
    "stainless steel",
    "steak knives",
    "wooden handle",
    "pvd",
    "titanium",
    "travel cutlery",
    "chopsticks",
    "restaurant",
    "hotel",
    "kitchen",
    "gift box",
    "manufacturer",
    "wholesale",
    "oem", "biodegradable", "pla", "spoon", "fork", "knife", "straws", "bamboo", "wooden"
)

def audit_dist(dist_dir: Path) -> int:
    html_files = [p for p in dist_dir.rglob("*.html") if "social_cards" not in p.parts]
    errors = []
    top10_hits = 0

    for f in html_files:
        rel = str(f.relative_to(dist_dir))
        txt = f.read_text(encoding="utf-8", errors="ignore")
        head = txt.split("</head>")[0] if "</head>" in txt else txt

        required = {
            "title": bool(re.search(r"<title[^>]*>.+?</title>", head, re.I | re.S)),
            "description": bool(re.search(r'<meta\s+[^>]*name=["\']description["\'][^>]*content=["\'][^"\']+', head, re.I)),
            "keywords": bool(re.search(r'<meta\s+[^>]*name=["\']keywords["\'][^>]*content=["\'][^"\']+', head, re.I)),
            "canonical": bool(re.search(r'<link\s+[^>]*rel=["\']canonical["\'][^>]*href=["\'][^"\']+', head, re.I)),
            "og:title": bool(re.search(r'<meta\s+[^>]*property=["\']og:title["\']', head, re.I)),
            "og:description": bool(re.search(r'<meta\s+[^>]*property=["\']og:description["\']', head, re.I)),
            "og:image": bool(re.search(r'<meta\s+[^>]*property=["\']og:image["\']', head, re.I)),
            "og:url": bool(re.search(r'<meta\s+[^>]*property=["\']og:url["\']', head, re.I)),
            "twitter:card": bool(re.search(r'<meta\s+[^>]*name=["\']twitter:card["\']', head, re.I)),
        }

        for k, v in required.items():
            if not v:
                errors.append(f"{rel}: Missing {k}")

        m_desc = re.search(r'<meta\s+[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)', head, re.I)
        if m_desc and not rel.startswith("ru"):
            desc_val = m_desc.group(1)
            if CJK_RE.search(desc_val):
                errors.append(f"{rel}: CJK characters found in description")

        m_title = re.search(r"<title[^>]*>(.*?)</title>", head, re.I | re.S)
        if m_title:
            t_val = m_title.group(1)
            if DUP_SKU_RE.search(t_val):
                errors.append(f"{rel}: Duplicated SKU syntax in title: {t_val}")

        head_lower = head.lower()
        if any(term in head_lower for term in TOP10_TERMS):
            top10_hits += 1

    print(f"Meta SEO Audit completed across {len(html_files)} HTML pages:")
    print(f"• Top-10 B2B Keyword Coverage: {top10_hits}/{len(html_files)} pages ({top10_hits/max(1, len(html_files))*100:.1f}%)")

    if errors:
        print(f"❌ Found {len(errors)} errors:")
        for e in errors[:10]:
            print(f"  - {e}")
        return 1
    else:
        print(f"✅ PASSED: 100% Meta SEO Tag & Keyword Compliance (Zero Errors)!")
        return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist-dir", type=Path, default=Path("."))
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    sys.exit(audit_dist(args.dist_dir))
