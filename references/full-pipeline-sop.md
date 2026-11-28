# Full Pipeline Standard Operating Procedure
1. Crawl & import 1688 tableware catalog into 12 B2B categories (`import_1688_catalog.py`)
2. Run Swift Vision OCR + codex-image-latest + Pillow sweep until `ZH_COUNT == 0`
3. Generate dual SVG logos & real-photo category banners (`generate_brand_assets.py`)
4. Build 21-module RenWork Export KB (`build_kb.py`) & `site_content.json` (`prepare_site_content.py`)
5. Compile Clean-URL static portal (`build_site.py`) + MA-DPP passports (`run_orchestrator.py`)
6. Pass OCR, Meta SEO & 100-point GEO benchmark, deploy and push IndexNow/GSC
