# Power BI — Solar EPC Procurement & Vendor Performance Dashboard Kit

![Power BI](https://img.shields.io/badge/Power_BI-Star_Schema_%26_DAX-F2C811?logo=powerbi&logoColor=black)
![Power Query](https://img.shields.io/badge/ETL-Power_Query_M-0F766E)
![Solar EPC](https://img.shields.io/badge/Domain-Solar_EPC_Procurement-F59E0B)
![JSON Theme](https://img.shields.io/badge/Theme-Importable_JSON-1E3A5F)

A **complete, recruiter-ready Power BI project kit** for tracking **Solar EPC Procurement Spend, P2P Cycle Duration (`BOQ → PO → GRN → Invoice → Payment`), Payment Settlement, Unit Price Benchmarks, and Material Returns**—built with a clean **Star Schema**, **Power Query (M) scripts**, **DAX measures library**, **custom JSON theme**, and **dashboard page blueprint previews**.

> **Honest Packaging Note:** Because GitHub cannot preview binary `.pbix` files and this kit was authored on Linux without Power BI Desktop, it ships **every ready-to-import Power BI component** (Star Schema CSVs, M code, DAX, JSON theme, and visual blueprints) so you can assemble a live `.pbix` in ~5 minutes on Windows. All data is **100% synthetic** (`1,800` POs, `30` vendors, `8` solar sites) — zero confidential company records.

---

## Dashboard Blueprint Previews

### Page 1 — Executive Procurement Overview
![Solar EPC P2P Executive Overview](visual_previews/page1_executive_overview.png)
- **KPI Strip:** Total PO Spend (`INR 379.3 Cr`), Active Vendors (`30`), On-Time Delivery (`43.5%`), Pending Delivery (`309` open POs), Outstanding Payable (`INR 110.4 Cr`).
- **Visuals:** Spend by Solar BoM Group (`PV Modules`, `BESS`, `Inverters`, `MMS`, `CSS`, `HT Cable`, `I&C`, `Civil`, `Cable`, `BOS`), Monthly Spend Trend, Payment Settlement Mix (`Down Pmt` / `Paid` / `Returns` / `Outstanding`), Avg P2P Cycle Duration (**80.3 days**), and Buyer Team Spend.

### Page 2 — Unit Price Benchmark & Vendor Returns
![Vendor Risk & Unit Price Benchmark](visual_previews/page2_vendor_price_benchmark.png)
- Normalized **Min / Avg / Max / Latest PO Unit Price** comparison across all solar BoM items.
- **Top 8 Vendors by Returns (INR Lakhs)** and **Project Spend by State (INR Cr)**.

---

## Star Schema Data Model (`1 -> *`, Single Direction)

```mermaid
flowchart TD
    V["dim_vendor (30 vendors)"] --> F1["fact_p2p_lines (1,800 PO lines)"]
    I["dim_item (12 solar BoM items)"] --> F1
    P["dim_project (8 sites)"] --> F1
    D["dim_date (2025–2026 FY Calendar)"] --> F1
    V --> F2["fact_down_payments"]
    P --> F2
    D --> F2
    V --> F3["fact_returns"]
    I --> F3
    D --> F3
```

---

## 5-Minute Power BI Desktop Assembly Guide

1. Open **Power BI Desktop** (Windows).
2. **Apply Custom Theme:** `View → Themes → Browse for themes` → select [`theme/Solar_Executive_Theme.json`](theme/Solar_Executive_Theme.json).
3. **Import Star Schema CSVs:** `Home → Get Data → Text/CSV` → import all 7 files from [`data/model/`](data/model/).
4. **Apply Power Query (M) ETL:** Optionally paste logic from [`power_query/transformations.m`](power_query/transformations.m) (update `PATH_TO_REPO`).
5. **Verify Model Relationships:** Mark `dim_date` as Date Table and confirm `1 -> *` single-direction links from all dimensions to facts.
6. **Add DAX Measures:** Create a `_Measures` table and copy measures from [`dax/measures_library.dax`](dax/measures_library.dax).

---

## Repository Contents

```text
powerbi-solar-p2p-vendor-dashboard/
├── data/model/                       # 7 clean Star Schema CSVs (Power BI ready)
├── power_query/transformations.m     # Power Query M ETL + FY Calendar generator
├── dax/measures_library.dax          # Spend, OTD%, P2P Cycle & Price DAX measures
├── theme/Solar_Executive_Theme.json  # Importable Power BI theme
├── visual_previews/                  # 2 full 16:9 dashboard blueprint PNGs
├── src/build_model_and_previews.py   # Reproducible generator script
└── README.md
```

## Author

**Raghav Ahir** — Data & Business Analyst | Power BI · SQL · Python · Solar EPC Analytics  
[GitHub](https://github.com/rahir19)
