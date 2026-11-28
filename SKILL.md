---
name: bochuangcutlery-export-site-master
description: Full-lifecycle B2B stainless steel cutlery, pure titanium camping utensils & biodegradable PLA tableware export portal builder, ChatGPT Search Top-10 B2B & Google Trends fusion benchmark, 792-SKU 12-category 1688 catalog importer, Swift Vision OCR + codex-image-latest image translator, dual SVG logo generator, Meta SEO optimizer, 8-stage MA-DPP orchestrator, SSH/IndexNow/GSC deployer, and Reddit CRED 2+1 flywheel for Jieyang Bochuang Hardware Products Co., Ltd. (BOCHUANG / cutleryoem.com).
---

# BOCHUANG Cutlery Export Site Master (`bochuangcutlery-export-site-master`)

Portable cross-agent skill (compatible with **Antigravity**, **Codex CLI**, and **Claude Code**) covering the complete 10-stage B2B export portal engineering, **ChatGPT Search Top-10 B2B × Google Trends Fusion** citation architecture, Swift Vision OCR + `codex-image-latest` product photo localization (`ZH_COUNT == 0`), EU ESPR ISO/IEC 15459 Node `100015` digital product passports, and organic growth pipeline for **Jieyang Bochuang Hardware Products Co., Ltd. (揭阳市博创五金制品有限公司 / BOCHUANG)** (`cutleryoem.com`, FOB Shantou / Shenzhen Port).

## End-to-End Pipeline (`scripts/`)
1. **1688 Multi-Store Catalog Importer (`scripts/import_1688_catalog.py`)**: Deduplicates and cleans crawled 1688 tableware offers, strips third-party store leaks, classifies 792 real SKUs across 12 Clean-URL B2B categories, downloads `800×800` RGB JPEGs, and fuses ChatGPT × Google Trends keywords into `<title>`, `<meta name="keywords">`, `<meta name="description">`, and Clean-URL slugs.
2. **Product Image OCR & Localization (`scripts/audit_and_translate_images.py`, `scripts/localize_1688_images.py`)**:
   - `--mode ocr`: Scans all `site/images/products/*.jpg` via macOS Swift Vision OCR.
   - `localize_1688_images.py`: Layer 1 Pillow border/watermark cleanup + Layer 2 `codex-image-latest edit` (`gpt-image-2.6-sunburst`) + Layer 3 Pillow bbox sweep until `ZH_COUNT == 0`.
3. **Enterprise Knowledge Base & Content (`scripts/build_kb.py`, `scripts/prepare_site_content.py`)**: Builds the 21-module RenWork Export KB grounded in real catalog and factory facts.
4. **Dual-Contrast Vector Brand Assets (`scripts/generate_brand_assets.py`)**: Generates `/images/logo.svg`, `/images/logo-light.svg`, favicons, and real-photo composite category banners without overwriting translated product photos.
5. **Clean-URL Static Compiler (`scripts/build_site.py`)**: Compiles 12 category hubs, 792 SKU pages (`/product/<slug>`), `/oem-odm`, `/certifications`, `/about`, `/contact`, `/sustainability`, `/ru`, 6 `/guides/*`, `sitemap.xml`, `robots.txt`, `/llms.txt`, `/ai/chatgpt-search-index.json` into `site/dist/`.
6. **Meta Tag SEO & 100-Pt GEO Auditors (`scripts/optimize_meta_seo.py`, `scripts/audit_chatgpt_geo_benchmark.py`)**: Verifies 100% Meta tag coverage and 100/100 ChatGPT × Google Trends score.
7. **MA-DPP & Growth Orchestrator (`scripts/run_orchestrator.py`)**: Compiles 792 `/dpp/dpp-*` passports + `/ma-dpp` + `sitemap-dpp.xml`, Reddit CRED `2+1` schedule, and 60-day social cards.
8. **IndexNow/GSC Deploy & Honeypot Server (`scripts/deploy_and_submit_gsc.py`, `scripts/submit_gsc.py`, `scripts/server.py`)**.

## Quick Verification
```bash
cp .env.example .env
python3 tests/verify_bochuang_skill.py
python3 scripts/audit_and_translate_images.py --mode ocr --prod-dir site/dist/images/products
python3 scripts/optimize_meta_seo.py --dist-dir site/dist --audit
python3 scripts/audit_chatgpt_geo_benchmark.py --dist-dir site/dist
```
