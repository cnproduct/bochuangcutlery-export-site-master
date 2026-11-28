---
name: bochuangcutlery-export-site-master
description: Full-lifecycle B2B stainless steel cutlery & tableware export portal builder, ChatGPT Search Top-10 B2B & Google Trends fusion benchmark, 210-SKU 10-category catalog importer, dual SVG logo generator, Meta SEO optimizer, 8-stage MA-DPP orchestrator, SSH/IndexNow/GSC deployer, and Reddit CRED 2+1 flywheel for Jieyang Bochuang Hardware Products Co., Ltd. (BOCHUANG / bochuangcutlery.com).
---

# BOCHUANG Cutlery Export Site Master (`bochuangcutlery-export-site-master`)

Portable cross-agent skill (compatible with **Antigravity**, **Codex CLI**, and **Claude Code**) covering the complete 10-stage B2B export portal engineering, **ChatGPT Search Top-10 B2B × Google Trends Fusion** citation architecture, EU ESPR ISO/IEC 15459 Node `100015` digital product passports, and organic growth pipeline for **Jieyang Bochuang Hardware Products Co., Ltd. (揭阳市博创五金制品有限公司 / BOCHUANG)** located in Jieyang, Guangdong, China ("China's Cutlery Capital", FOB Shantou / Shenzhen Port).

## End-to-End 10-Stage Pipeline (`scripts/`)
1. **Enterprise Knowledge Base Builder (`scripts/build_kb.py`)**: Builds the 21-module RenWork Export KB grounded strictly in verified factory and catalog facts (`00_kb_governance`..`products_master.json`, 210 SKUs across 10 categories).
2. **Dual-Contrast Vector & PNG Brand Assets (`scripts/generate_brand_assets.py`)**: Generates `/images/logo.svg` (light backgrounds), `/images/logo-light.svg` (dark header/footer high contrast `#FAF9F5` + `#D97706`), favicons, category real-photo banners, and 210 clean product showcase images without watermarks.
3. **Clean-URL Static Compiler + ChatGPT Search & Meta SEO (`scripts/build_site.py`)**: Compiles 10 category hubs (each with Answer-First BLUF, Top-10 Spec Matrix Table, Question-Based FAQ & `CollectionPage` JSON-LD), 210 SKU pages (`/product/<slug>` with Question H2 & B2B `Offer` JSON-LD), `/oem-odm` (`HowTo` + `FAQPage`), 6 dedicated Google Trends `/guides/*` pages, RU/CIS portal (`/ru`), Clean-URL `sitemap.xml` (zero `.html`, zero `?`), explicit `OAI-SearchBot` / `ChatGPT-User` `robots.txt`, `/llms.txt`, `/ai/chatgpt-search-index.json`, and `dist/`.
4. **Meta Tag SEO Optimizer & Auditor (`scripts/optimize_meta_seo.py`)**: Enforces concise SKU-deduplicated `<title>`, ChatGPT × Google Trends Top-10 `<meta name="keywords">`, pure-English 145–160 char `<meta name="description">`, `robots`, `og:*`, `twitter:*`, and `canonical` across every page in `dist/` (`templates/meta-seo-rules.json`).
5. **ChatGPT Search Top-10 B2B × Google Trends Benchmark Auditor (`scripts/audit_chatgpt_geo_benchmark.py`)**: Runs a 100-point (10 dimensions × 10 pts) automated scorecard against `dist/` (`templates/chatgpt-top10-trends-benchmark.json`, `references/chatgpt-search-geo-standard.md`).
6. **8-Stage MA-DPP & Growth-Loop Orchestrator (`scripts/run_orchestrator.py`)**: Compiles ISO/IEC 15459 Node `100015` digital product passports (`/ma-dpp`, 210 `/dpp/dpp-*` pages with full Meta/OG tags, `sitemap-dpp.xml`), WAI-ARIA breadcrumbs, 60-day social cards, Trend×Reddit CRED `2+1` scheduler, and anti-hallucination FAQ + `market-trend-brief.json` sanitizer.
7. **Env-Driven Deploy, IndexNow & GSC Submission (`scripts/deploy_and_submit_gsc.py`)**: Pre-flight verification, broadcasts all sitemap URLs to IndexNow, and prepares Google Search Console submission.
8. **Honeypot-Guarded Export Server (`scripts/server.py`)**: Local dev preview & honeypot-protected `/api/inquiry` handler.

## Quick Verification
```bash
cp .env.example .env
python3 tests/verify_bochuang_skill.py
python3 scripts/optimize_meta_seo.py --dist-dir /path/to/site/dist --audit
python3 scripts/audit_chatgpt_geo_benchmark.py --dist-dir /path/to/site/dist
```
