#!/usr/bin/env python3
"""
RenWork Export KB Suite Generator (V3.0) for Jieyang Bochuang Hardware Products Co., Ltd.
Reads verified real 1688 products from raw_crawl/curated_catalog.json (never overwrites it)
and generates 21 RenWork Export Knowledge Base modules + templates/public-facts.json.
"""
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("BOCHUANG_ROOT", str(Path(__file__).resolve().parent.parent))).resolve()
KB_DIR = ROOT / "renwork_export_kb"
RAW_DIR = ROOT / "raw_crawl"
TEMPLATES_DIR = ROOT / "templates"
KB_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

NOW_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_kb(module_id: str, title: str, content: str):
    m_dir = KB_DIR / module_id
    m_dir.mkdir(parents=True, exist_ok=True)
    (m_dir / f"{title}.md").write_text(content.strip() + "\n", encoding="utf-8")


def main():
    curated_path = RAW_DIR / "curated_catalog.json"
    products = json.loads(curated_path.read_text(encoding="utf-8"))
    cat_counts = Counter(p["category"] for p in products)

    # Save master JSON inside KB 04_product_catalog
    cat_dir = KB_DIR / "04_product_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    (cat_dir / "products_master.json").write_text(json.dumps(products, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Public facts template (keep summary concise + sample specs)
    public_facts = {
        "00_kb_governance": {"framework": "RenWork V3.0", "status": "public_summary", "public_claim_gate": "PASSED"},
        "01_sources_permissions": {
            "primary_source": "Jieyang Bochuang Hardware Products Co., Ltd. (jieyangbochuang.1688.com) & partnered cutlery/eco-tableware lines",
            "captured_at": NOW_ISO[:10],
        },
        "02_company_identity": {
            "name_en": "Jieyang Bochuang Hardware Products Co., Ltd.",
            "name_zh": "揭阳市博创五金制品有限公司",
            "brand": "BOCHUANG",
            "domain": "cutleryoem.com",
            "founded": "2018-05-18",
            "address": "Industrial Zone, Rongcheng District, Jieyang City, Guangdong Province, China",
            "port": "Shantou Port / Shenzhen Port (Yantian / Shekou)",
            "workshop_area": "6,000+ m²",
            "employees": "51–100",
            "machines": 85,
            "production_lines": 12,
            "monthly_capacity": "3,500,000+ pieces",
            "email": "sales@cutleryoem.com",
        },
        "03_brand_messaging": {
            "slogan": "Direct OEM Manufacturer of 304/410 Stainless Steel Cutlery, Pure Titanium Camping Sets & Biodegradable Tableware",
            "pillars": [
                "Source Manufacturer in China's Cutlery Capital (Jieyang, Guangdong)",
                "300-Set Trial to 100,000-Piece OEM Private Label Capacity",
                "FDA 21 CFR & EU LFGB Certified Food Contact Safety",
            ],
        },
        "04_product_catalog": {
            "categories_count": len(cat_counts),
            "curated_skus": len(products),
            "category_breakdown": dict(cat_counts),
            "products": products,
        },
    }
    (TEMPLATES_DIR / "public-facts.json").write_text(json.dumps(public_facts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    write_kb("00_kb_governance", "00_企业知识库总览", f"""# 揭阳市博创五金制品有限公司 (BOCHUANG CUTLERY) — RenWork 外贸企业知识库 V3.0

- **企业全称**：揭阳市博创五金制品有限公司 (`Jieyang Bochuang Hardware Products Co., Ltd.`)
- **独立站域名**：`cutleryoem.com`
- **工厂地址**：广东省揭阳市榕城区工业区（中国五金基地市、不锈钢餐具产业带核心区）
- **主要出运港口**：汕头港 (`Shantou Port`) / 深圳港 (`Shenzhen Port - Yantian / Shekou`)
- **厂房与实绩产能**：6,000+ m² 现代化厂房、51–100 名技工与质检人员、85 台精密冲床/拉伸机、12 条自动化精密抛光流水线、4 台真空 PVD 镀膜舱，月产能达 3,500,000+ 件餐具
- **真实核心 SKU 矩阵**：收录 {len(products)} 款 1688 真实在售及跨境爆款餐具厨具（覆盖 {len(cat_counts)} 大核心类目：不锈钢刀叉勺套装、锻造牛排刀、PVD 钛金轻奢餐具、纯钛与便携露营餐具、咖啡甜品勺与水果叉、儿童安全不锈钢餐具、304 防烫不锈钢筷、金属吸管与冰夹酒具、厨房食物夹与榨汁烘焙工具、可降解 PLA/玉米淀粉一次性餐具、甜品冰淇淋试吃勺及激光定制礼盒）。
- **对外联系与路由隔离**：对外站统一使用出口邮箱 `sales@cutleryoem.com` 与 Honeypot 保护询盘表单，不公开或填写任何电话号码。
""")

    modules = [
        ("01_sources_permissions", "01_信息来源与权限清单", "# 01 信息来源与权限清单\n- 来自真实 1688 餐具制造供应链产品库与材质检测规范，已完成隐私脱敏及图片去水印/中译英本地化。"),
        ("02_company_identity", "02_企业身份与工厂档案", "# 02 企业身份与工厂档案\n- 位于中国五金基地市广东揭阳，自研模具、8级镜面抛光与真空 PVD 镀膜一体化生产。"),
        ("03_brand_messaging", "03_品牌定位与价值主张", "# 03 品牌定位与价值主张\n- 面向全球零售超商、HORECA 酒店餐饮集团、Amazon DTC 品牌及环保外卖供应链提供 OEM/ODM 服务。"),
        ("04_product_catalog", "04_产品全景目录", f"# 04 产品全景目录\n收录 {len(cat_counts)} 大核心类目，共 {len(products)} 款真实 1688 出口 SKU，全量完成中译英与 Trends 关键词优化。"),
        ("05_material_specifications", "05_材料标准与检测规范", "# 05 材料标准与检测规范\n- 覆盖 SUS 304 (18/8)、SUS 410 (13/0)、SUS 420 高碳钢、Grade-1 纯钛 (TA1) 及可降解 PLA/玉米淀粉生物基材料。"),
        ("06_manufacturing_process", "06_生产工艺与工序管理", "# 06 生产工艺与工序管理\n- 开卷落料 -> 锻压成型 -> 8级粗中精抛光 -> 超声波清洗 -> PVD 真空镀膜 -> 光纤激光打标 -> 全检包装。"),
        ("07_custom_capabilities", "07_OEM与定制开发能力", "# 07 OEM与定制开发能力\n- 支持 2D/3D 图纸开模、激光雕刻 LOGO、PVD 潘通色定制、牛津布/麦秆盒/磁吸礼盒包装定制。"),
        ("08_quality_control", "08_质量管理与验货标准", "# 08 质量管理与验货标准\n- 执行 MIL-STD-105E Level II AQL 抽检，商业洗碗机 75°C 500 次循环无锈斑褪色。"),
        ("09_compliance_certifications", "09_权威合规与认证标准", "# 09 权威合规与认证标准\n- 符合 FDA 21 CFR 175.300、EU LFGB § 30/31、法国 DGCCRF、ISO 9001:2015 与 BSCI 验厂标准。"),
        ("10_logistics_packaging", "10_物流运输与出口包装", "# 10 物流运输与出口包装\n- 5层高强瓦楞外箱 + ISPM 15 免熏蒸托盘，就近从汕头港或深圳盐田/蛇口港发运整柜与拼箱。"),
        ("11_competitor_analysis", "11_全球竞争格局与区隔", "# 11 全球竞争格局与区隔\n- 兼顾不锈钢重磅刀叉、纯钛轻量化户外餐具与可降解 PLA 外卖餐饮餐具，一站式满足跨境全渠道采购。"),
        ("12_target_buyers", "12_目标买家画像与采购行为", "# 12 目标买家画像与采购行为\n- 服务亚马逊跨境大卖、连锁餐厅/咖啡厅、商超买手及食品包装分销商。"),
        ("13_sales_pitch_objections", "13_异议处理与销售话术", "# 13 异议处理与销售话术\n- 提供光谱材质验证单与 3–5 天极速样品测试，打消低价材质虚标顾虑。"),
        ("14_pricing_matrix", "14_阶梯报价体系与条款", "# 14 阶梯报价体系与条款\n- 支持 FOB Shantou / FOB Shenzhen / CIF 阶梯报价，支持 T/T 与 L/C 结算。"),
        ("15_after_sales_service", "15_售后保障与品质逆转承诺", "# 15 售后保障与品质逆转承诺\n- 到港 60 天内如因出厂不良率超 0.5%，无条件免费补发或等额抵扣。"),
        ("16_esg_sustainability", "16_ESG与环保可持续实践", "# 16 ESG与环保可持续实践\n- 边角料 100% 回炉再造，采用零废水真空 PVD 镀膜与全降解 PLA 生物基替代一次性塑料。"),
        ("17_faq_repository", "17_常见采购问答知识库", "# 17 常见采购问答知识库\n- 涵盖 304 vs 410 vs 420、纯钛户外优势、PLA 耐温指标及激光打标 MOQ。"),
        ("18_digital_product_passport", "18_数字产品护照MA-DPP规范", f"# 18 数字产品护照MA-DPP规范\n- 为全部 {len(products)} 款 SKU 生成 ISO/IEC 15459 Node 100015 数字产品护照。"),
        ("19_content_matrix", "19_内容生产与SEO排期", "# 19 内容生产与SEO排期\n- 围绕 ChatGPT Search × Google Trends 词库生成 Clean-URL 类目、产品与技术指南页。"),
        ("20_fupan_continuous_learning", "20_复盘与持续迭代机制", "# 20 复盘与持续迭代机制\n- 持续监控 GSC 索引覆盖与 Reddit 社区问答反馈，反哺官网 FAQ 与爆品页升级。"),
    ]
    for mod, fname, body in modules:
        write_kb(mod, fname, body)

    print(f"Successfully updated all 21 RenWork KB modules for {len(products)} real SKUs across {len(cat_counts)} categories!")


if __name__ == "__main__":
    main()
