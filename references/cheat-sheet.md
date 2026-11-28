# Quick Commands Cheat Sheet
- Import 1688 catalog: `python3 scripts/import_1688_catalog.py`
- Localize images (ZH_COUNT==0): `python3 scripts/localize_1688_images.py`
- Compile site: `python3 scripts/build_site.py`
- Run OCR gate: `python3 scripts/audit_and_translate_images.py --mode ocr --prod-dir site/dist/images/products`
- Run SEO audit: `python3 scripts/optimize_meta_seo.py --dist-dir site/dist --audit`
- Run GEO benchmark: `python3 scripts/audit_chatgpt_geo_benchmark.py --dist-dir site/dist`
- Run MA-DPP & Reddit flywheel: `python3 scripts/run_orchestrator.py`
- Run verification tests: `python3 tests/verify_bochuang_skill.py`
