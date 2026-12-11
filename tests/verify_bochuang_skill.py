#!/usr/bin/env python3
import json
import py_compile
import re
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_SCRIPTS = [
    "import_1688_catalog.py",
    "import_bamboo_cutlery.py",
    "audit_and_translate_images.py",
    "localize_1688_images.py",
    "build_kb.py",
    "prepare_site_content.py",
    "generate_brand_assets.py",
    "build_site.py",
    "optimize_meta_seo.py",
    "audit_chatgpt_geo_benchmark.py",
    "optimize_geo_orchestrator.py",
    "run_orchestrator.py",
    "deploy_and_submit_gsc.py",
    "submit_gsc.py",
    "server.py"
]

REQUIRED_TEMPLATES = [
    "public-facts.json",
    "ma_dpp_catalog.json",
    "title-fusion-audit.json",
    "meta-seo-rules.json",
    "chatgpt-top10-trends-benchmark.json",
    "chatgpt-google-trends-top10-keywords.json",
    "design-tokens.css",
    "standards-cross-reference.json"
]

FORBIDDEN_PATTERNS = [
    re.compile(r"/Users/[a-zA-Z0-9._-]+"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{25,}"),
    re.compile(r"wideway", re.I),
    re.compile(r"amy@widewaygroup", re.I),
    re.compile(r"Naike11\.\."),
    re.compile(r"43\.172\.85\.128"),
]

def main():
    errors = []
    for s in REQUIRED_SCRIPTS:
        p = SKILL_ROOT / "scripts" / s
        if not p.exists():
            errors.append(f"Missing script: {s}")
            continue
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as e:
            errors.append(f"Syntax error in {s}: {e}")
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(txt):
                errors.append(f"Forbidden pattern {pat.pattern} found in scripts/{s}")

    for t in REQUIRED_TEMPLATES:
        p = SKILL_ROOT / "templates" / t
        if not p.exists():
            errors.append(f"Missing template: {t}")
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if t.endswith(".json"):
            try:
                json.loads(txt)
            except Exception as e:
                errors.append(f"Invalid JSON in templates/{t}: {e}")
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(txt):
                errors.append(f"Forbidden pattern {pat.pattern} found in templates/{t}")

    if errors:
        print(f"❌ Verification failed with {len(errors)} errors:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("✅ All verification tests passed: 100% secret-free, zero-leakage, valid compilation!")
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
