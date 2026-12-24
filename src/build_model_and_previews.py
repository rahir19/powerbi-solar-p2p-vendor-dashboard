"""Build clean Star Schema CSVs and realistic Power BI dashboard page previews.

Exports 7 Power-BI-ready CSVs under ``data/model/`` (100% synthetic data)
and renders 2 crisp 16:9 dashboard mockups under ``visual_previews/`` showing
the exact KPI layout, color theme, and visuals to reproduce in Power BI Desktop.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "data" / "model"
PREVIEW_DIR = ROOT / "visual_previews"
SEED = 707

NAVY = "#1E3A5F"
TEAL = "#0F766E"
AMBER = "#F59E0B"
SKY = "#38BDF8"
RED = "#DC2626"
SLATE = "#64748B"
BG = "#F1F5F9"
CARD_BORDER = "#CBD5E1"

plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 160})


def generate_star_schema() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(SEED)

    item_specs = [
        ("ITM-001", "TOPCon Bifacial Module 580Wp", "PV Modules", 9400.0, (120, 600)),
        ("ITM-002", "Mono-PERC Module 545Wp", "PV Modules", 8500.0, (140, 650)),
        ("ITM-003", "BESS Rack 500kWh", "BESS", 1920000.0, (1, 4)),
        ("ITM-004", "String Inverter 110kW", "Inverters", 240000.0, (2, 10)),
        ("ITM-005", "Central Inverter 3.125MW", "Inverters", 1680000.0, (1, 3)),
        ("ITM-006", "Module Mounting Structure (MT)", "MMS", 74500.0, (10, 50)),
        ("ITM-007", "33kV HT XLPE Cable (km)", "HT Cable", 188000.0, (1, 8)),
        ("ITM-008", "4 sqmm DC Solar Cable (km)", "Cable", 69000.0, (3, 14)),
        ("ITM-009", "Compact Substation 2.5MVA", "CSS", 675000.0, (1, 3)),
        ("ITM-010", "Combiner Box IP65", "BOS", 43500.0, (4, 16)),
        ("ITM-011", "Civil & Piling Pkg", "Civil", 155000.0, (2, 9)),
        ("ITM-012", "I&C Mechanical & Electrical", "I&C", 295000.0, (1, 5)),
    ]
    dim_item = pd.DataFrame(
        [(c, n, g, p) for c, n, g, p, _ in item_specs],
        columns=["item_code", "item_name", "item_group", "std_rate_inr"],
    )

    projects = [
        ("PRJ-01", "Kutch Park Alpha", "Gujarat", "Utility-Scale", 50),
        ("PRJ-02", "Rajkot C&I Beta", "Gujarat", "C&I", 8),
        ("PRJ-03", "Bikaner Park Gamma", "Rajasthan", "Utility-Scale", 65),
        ("PRJ-04", "Jodhpur Hybrid Delta", "Rajasthan", "Utility-Scale", 40),
        ("PRJ-05", "Solapur Site Epsilon", "Maharashtra", "C&I", 12),
        ("PRJ-06", "Rewa Park Zeta", "Madhya Pradesh", "Utility-Scale", 45),
        ("PRJ-07", "Tumkur Park Eta", "Karnataka", "Utility-Scale", 35),
        ("PRJ-08", "Coimbatore C&I Theta", "Tamil Nadu", "C&I", 10),
    ]
    dim_project = pd.DataFrame(
        projects, columns=["project_code", "project_name", "state", "segment", "capacity_mw"]
    )

    states = ["Gujarat", "Rajasthan", "Maharashtra", "Karnataka", "Tamil Nadu", "Madhya Pradesh"]
    vendors = []
    for i in range(1, 31):
        grp = str(rng.choice(["Supplier", "Service", "TA"], p=[0.68, 0.24, 0.08]))
        st = str(rng.choice(states))
        terms = str(rng.choice(["Net 30", "Net 45", "Net 60", "20% Adv / 80% LC"], p=[0.30, 0.34, 0.20, 0.16]))
        vendors.append((f"VND-{i:03d}", f"Solar Partner {i:02d}", grp, st, terms))
    dim_vendor = pd.DataFrame(vendors, columns=["vendor_code", "vendor_name", "vendor_group", "state", "payment_terms"])

    dates = pd.date_range("2025-01-01", "2026-12-31", freq="D")
    dim_date = pd.DataFrame(
        {
            "Date": dates.strftime("%Y-%m-%d"),
            "Year": dates.year,
            "MonthNo": dates.month,
            "Month": dates.strftime("%b"),
            "YearMonth": dates.strftime("%Y-%m"),
            "Quarter": "Q" + dates.quarter.astype(str),
            "FiscalYear": ["FY" + str(d.year + 1 if d.month >= 4 else d.year) for d in dates],
        }
    )

    buyers = ["Buyer A", "Buyer B", "Buyer C", "Buyer D", "Buyer E"]
    p2p_rows, dp_rows, ret_rows = [], [], []

    for i in range(1, 1801):
        po_num = f"PO-{50000 + i}"
        po_dt = pd.Timestamp("2025-01-15") + pd.Timedelta(days=int(rng.integers(0, 560)))
        vcode = dim_vendor.iloc[int(rng.integers(0, len(dim_vendor)))]["vendor_code"]
        pcode = dim_project.iloc[int(rng.integers(0, len(dim_project)))]["project_code"]
        icode, iname, igrp, base_p, (qlo, qhi) = item_specs[int(rng.integers(0, len(item_specs)))]
        buyer = str(rng.choice(buyers, p=[0.26, 0.22, 0.20, 0.18, 0.14]))

        qty = int(rng.integers(qlo, qhi + 1))
        drift = 1.0 + 0.005 * ((po_dt.year - 2025) * 12 + po_dt.month - 1)
        unit_p = round(max(base_p * 0.80, base_p * drift * float(rng.normal(1.0, 0.055))), 2)
        line_total = round(qty * unit_p, 2)

        boq_to_po = int(np.clip(round(rng.normal(22, 7)), 5, 55))
        promised_lead = int(np.clip(round(rng.normal(21, 5)), 10, 42))
        promised_dt = po_dt + pd.Timedelta(days=promised_lead)

        delivered = rng.random() < 0.84
        po_status = "Closed" if delivered else "Open"
        open_qty = 0 if delivered else qty

        dp_amt = 0.0
        if rng.random() < 0.36:
            dp_amt = round(line_total * float(rng.choice([0.10, 0.15, 0.20, 0.25])), 2)
            dp_rows.append(
                {
                    "dp_number": f"DP-{len(dp_rows) + 1:05d}",
                    "po_number": po_num,
                    "dp_date": (po_dt + pd.Timedelta(days=int(rng.integers(2, 9)))).strftime("%Y-%m-%d"),
                    "vendor_code": vcode,
                    "project_code": pcode,
                    "dp_amount_inr": dp_amt,
                }
            )

        if delivered:
            delay = int(max(-3, round(rng.normal(1.2, 5.0))))
            po_to_grn = max(6, promised_lead + delay)
            grn_dt = po_dt + pd.Timedelta(days=po_to_grn)
            delay_pos = max(0, (grn_dt - promised_dt).days)
            grn_to_inv = int(np.clip(round(rng.normal(9, 4)), 1, 28))
            inv_dt = grn_dt + pd.Timedelta(days=grn_to_inv)

            paid_amt = 0.0
            pmt_dt_str = ""
            inv_to_pmt = np.nan
            if rng.random() < 0.80:
                inv_to_pmt = int(np.clip(round(rng.normal(26, 9)), 6, 65))
                pmt_dt = inv_dt + pd.Timedelta(days=inv_to_pmt)
                pmt_dt_str = pmt_dt.strftime("%Y-%m-%d")
                paid_amt = round(max(0.0, line_total - dp_amt), 2)

            if rng.random() < 0.085:
                rqty = max(1, int(round(qty * float(rng.uniform(0.03, 0.12)))))
                ret_rows.append(
                    {
                        "return_id": f"RET-{len(ret_rows) + 1:04d}",
                        "po_number": po_num,
                        "return_date": (inv_dt + pd.Timedelta(days=int(rng.integers(4, 18)))).strftime("%Y-%m-%d"),
                        "vendor_code": vcode,
                        "item_code": icode,
                        "return_qty": rqty,
                        "return_amount_inr": round(rqty * unit_p, 2),
                    }
                )

            p2p_rows.append(
                {
                    "po_number": po_num,
                    "po_date": po_dt.strftime("%Y-%m-%d"),
                    "promised_date": promised_dt.strftime("%Y-%m-%d"),
                    "grn_date": grn_dt.strftime("%Y-%m-%d"),
                    "invoice_date": inv_dt.strftime("%Y-%m-%d"),
                    "payment_date": pmt_dt_str,
                    "vendor_code": vcode,
                    "item_code": icode,
                    "project_code": pcode,
                    "buyer": buyer,
                    "po_status": po_status,
                    "po_qty": qty,
                    "pending_qty": open_qty,
                    "unit_price_inr": unit_p,
                    "line_total_inr": line_total,
                    "paid_amount_inr": paid_amt,
                    "boq_to_po_days": boq_to_po,
                    "po_to_grn_days": po_to_grn,
                    "grn_to_inv_days": grn_to_inv,
                    "inv_to_pmt_days": inv_to_pmt,
                    "delay_days": delay_pos,
                }
            )
        else:
            p2p_rows.append(
                {
                    "po_number": po_num,
                    "po_date": po_dt.strftime("%Y-%m-%d"),
                    "promised_date": promised_dt.strftime("%Y-%m-%d"),
                    "grn_date": "",
                    "invoice_date": "",
                    "payment_date": "",
                    "vendor_code": vcode,
                    "item_code": icode,
                    "project_code": pcode,
                    "buyer": buyer,
                    "po_status": po_status,
                    "po_qty": qty,
                    "pending_qty": open_qty,
                    "unit_price_inr": unit_p,
                    "line_total_inr": line_total,
                    "paid_amount_inr": 0.0,
                    "boq_to_po_days": boq_to_po,
                    "po_to_grn_days": np.nan,
                    "grn_to_inv_days": np.nan,
                    "inv_to_pmt_days": np.nan,
                    "delay_days": np.nan,
                }
            )

    tables = {
        "dim_vendor": dim_vendor,
        "dim_item": dim_item,
        "dim_project": dim_project,
        "dim_date": dim_date,
        "fact_p2p_lines": pd.DataFrame(p2p_rows),
        "fact_down_payments": pd.DataFrame(dp_rows),
        "fact_returns": pd.DataFrame(ret_rows),
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(MODEL_DIR / f"{name}.csv", index=False)
    return tables


def draw_card(fig: plt.Figure, x: float, y: float, w: float, h: float, title: str, value: str, sub: str, accent: str) -> None:
    rect = mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
        facecolor="white", edgecolor=CARD_BORDER, linewidth=1.1, transform=fig.transFigure, zorder=1,
    )
    bar = mpatches.Rectangle((x, y + h - 0.009), w, 0.009, facecolor=accent, transform=fig.transFigure, zorder=2)
    fig.patches.extend([rect, bar])
    fig.text(x + 0.013, y + h - 0.036, title, fontsize=8.8, fontweight="bold", color=SLATE)
    fig.text(x + 0.013, y + 0.043, value, fontsize=19, fontweight="bold", color=NAVY)
    fig.text(x + 0.013, y + 0.015, sub, fontsize=8.0, color=TEAL, fontweight="bold")


def render_page1_overview(tables: dict[str, pd.DataFrame]) -> dict:
    p2p = tables["fact_p2p_lines"].merge(tables["dim_item"], on="item_code")
    dp = tables["fact_down_payments"]
    ret = tables["fact_returns"]

    total_spend_cr = p2p["line_total_inr"].sum() / 1e7
    dp_cr = dp["dp_amount_inr"].sum() / 1e7
    pmt_cr = p2p["paid_amount_inr"].sum() / 1e7
    ret_cr = ret["return_amount_inr"].sum() / 1e7
    out_cr = max(0.0, total_spend_cr - dp_cr - pmt_cr - ret_cr)
    deliv_n = int((p2p["po_status"] == "Closed").sum())
    pend_n = int((p2p["po_status"] == "Open").sum())
    otd_pct = 100.0 * float((p2p.loc[p2p["po_status"] == "Closed", "delay_days"] <= 0).mean())

    fig = plt.figure(figsize=(15.5, 8.7), facecolor=BG)

    # Top header banner (Power BI canvas header)
    header = mpatches.Rectangle((0, 0.90), 1, 0.10, facecolor=NAVY, transform=fig.transFigure, zorder=0)
    amber_line = mpatches.Rectangle((0, 0.893), 1, 0.007, facecolor=AMBER, transform=fig.transFigure, zorder=1)
    fig.patches.extend([header, amber_line])
    fig.text(0.025, 0.945, "Solar EPC Procurement & Vendor Performance — Executive Overview", fontsize=17, fontweight="bold", color="white", va="center")
    fig.text(0.025, 0.916, "Power BI Blueprint Preview (Page 1 of 2)  |  Synthetic SAP B1 Star Schema  |  FY2025–FY2026", fontsize=9.8, color="#CBD5E1", va="center")
    fig.text(0.975, 0.945, "ACTIVE FILTERS:  All Sites  ·  All Categories", fontsize=9.5, fontweight="bold", color="#FCD34D", ha="right", va="center")

    # Row 1: 5 KPI Cards
    draw_card(fig, 0.02, 0.74, 0.18, 0.125, "TOTAL PO SPEND", f"INR {total_spend_cr:.1f} Cr", f"{len(p2p):,} Total Orders", AMBER)
    draw_card(fig, 0.215, 0.74, 0.18, 0.125, "ACTIVE VENDORS", f"{p2p['vendor_code'].nunique()}", "Across 6 Indian States", NAVY)
    draw_card(fig, 0.41, 0.74, 0.18, 0.125, "ON-TIME DELIVERY", f"{otd_pct:.1f}%", f"{deliv_n:,} Delivered POs", TEAL)
    draw_card(fig, 0.605, 0.74, 0.18, 0.125, "PENDING DELIVERY", f"{pend_n:,}", f"{100*pend_n/len(p2p):.1f}% Open POs", RED)
    draw_card(fig, 0.80, 0.74, 0.18, 0.125, "OUTSTANDING PAYABLE", f"INR {out_cr:.1f} Cr", f"DP: {dp_cr:.1f} Cr · Ret: {ret_cr:.1f} Cr", SKY)

    # Row 2 Left: Spend by BoM Category
    ax1 = fig.add_axes([0.09, 0.40, 0.30, 0.27], facecolor="white")
    grp = p2p.groupby("item_group")["line_total_inr"].sum().sort_values(ascending=True) / 1e7
    ax1.barh(grp.index, grp.values, color=NAVY, height=0.65)
    ax1.set_title("PO Spend by Solar BoM Group (INR Cr)", fontsize=10.5, fontweight="bold", loc="left", pad=8, color=NAVY)
    ax1.set_xlim(0, grp.max() * 1.24)
    for i, v in enumerate(grp.values):
        ax1.text(v + 1.2, i, f"{v:.1f}", va="center", fontsize=7.8, fontweight="bold", color="#334155")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.tick_params(labelsize=8)

    # Row 2 Middle: Monthly Spend Trend
    ax2 = fig.add_axes([0.44, 0.40, 0.28, 0.27], facecolor="white")
    p2p_m = p2p.assign(ym=pd.to_datetime(p2p["po_date"]).dt.to_period("M").astype(str)).groupby("ym")["line_total_inr"].sum() / 1e7
    ax2.fill_between(range(len(p2p_m)), p2p_m.values, color=TEAL, alpha=0.18)
    ax2.plot(range(len(p2p_m)), p2p_m.values, color=TEAL, lw=2.2, marker="o", markersize=3.5)
    step = max(1, len(p2p_m) // 5)
    ax2.set_xticks(range(0, len(p2p_m), step))
    ax2.set_xticklabels([p2p_m.index[i][2:] for i in range(0, len(p2p_m), step)], fontsize=7.5)
    ax2.set_title("Monthly PO Spend Trend (INR Cr)", fontsize=10.5, fontweight="bold", loc="left", pad=8, color=NAVY)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.tick_params(labelsize=8)

    # Row 2 Right: Payment Cycle Donut
    ax3 = fig.add_axes([0.76, 0.40, 0.22, 0.27], facecolor="white")
    vals = [dp_cr, pmt_cr, ret_cr, out_cr]
    labels = ["Down Pmt", "Paid", "Returns", "Outstanding"]
    wedges, _, autotexts = ax3.pie(vals, autopct="%1.0f%%", startangle=110, colors=[AMBER, TEAL, RED, SLATE], wedgeprops={"width": 0.45, "edgecolor": "white"})
    for at in autotexts:
        at.set_fontsize(7.5)
        at.set_fontweight("bold")
    ax3.legend(wedges, labels, loc="lower center", bbox_to_anchor=(0.5, -0.18), ncol=2, frameon=False, fontsize=7.5)
    ax3.set_title("Payment Settlement Mix", fontsize=10.5, fontweight="bold", pad=4, color=NAVY)

    # Row 3 Left: P2P Cycle Duration (BOQ -> PO -> GRN -> Inv -> Pmt)
    ax4 = fig.add_axes([0.09, 0.08, 0.43, 0.23], facecolor="white")
    stage_lbls = ["BOQ → PO", "PO → GRN", "GRN → Invoice", "Invoice → Payment"]
    stage_vals = [
        float(p2p["boq_to_po_days"].mean()),
        float(p2p["po_to_grn_days"].mean()),
        float(p2p["grn_to_inv_days"].mean()),
        float(p2p["inv_to_pmt_days"].mean()),
    ]
    bars = ax4.bar(stage_lbls, stage_vals, color=[SKY, AMBER, NAVY, TEAL], width=0.52)
    ax4.set_ylim(0, max(stage_vals) * 1.32)
    for b, v in zip(bars, stage_vals):
        ax4.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.1f} days", ha="center", fontweight="bold", fontsize=8.8)
    ax4.set_title(f"Avg P2P Cycle Duration by Stage (Total: {sum(stage_vals):.1f} Days)", fontsize=10.5, fontweight="bold", loc="left", pad=8, color=NAVY)
    ax4.spines[["top", "right"]].set_visible(False)
    ax4.tick_params(labelsize=8.5)

    # Row 3 Right: Purchaser Order Distribution
    ax5 = fig.add_axes([0.59, 0.08, 0.37, 0.23], facecolor="white")
    b_df = p2p.groupby("buyer")["line_total_inr"].sum().sort_values() / 1e7
    ax5.barh(b_df.index, b_df.values, color=AMBER, height=0.58)
    ax5.set_xlim(0, b_df.max() * 1.24)
    for i, v in enumerate(b_df.values):
        ax5.text(v + 0.9, i, f"INR {v:.1f} Cr", va="center", fontsize=8.2, fontweight="bold")
    ax5.set_title("Spend Managed by Buyer Team (INR Cr)", fontsize=10.5, fontweight="bold", loc="left", pad=8, color=NAVY)
    ax5.spines[["top", "right"]].set_visible(False)
    ax5.tick_params(labelsize=8.5)

    fig.savefig(PREVIEW_DIR / "page1_executive_overview.png")
    plt.close(fig)

    return {
        "total_orders": int(len(p2p)),
        "delivered_orders": deliv_n,
        "pending_orders": pend_n,
        "total_spend_cr": round(float(total_spend_cr), 2),
        "down_payments_cr": round(float(dp_cr), 2),
        "paid_cr": round(float(pmt_cr), 2),
        "returns_cr": round(float(ret_cr), 2),
        "outstanding_cr": round(float(out_cr), 2),
        "otd_pct": round(otd_pct, 1),
        "avg_total_p2p_days": round(sum(stage_vals), 1),
    }


def render_page2_price_and_returns(tables: dict[str, pd.DataFrame]) -> None:
    p2p = tables["fact_p2p_lines"].merge(tables["dim_item"], on="item_code")
    ret = tables["fact_returns"].merge(tables["dim_vendor"], on="vendor_code")

    fig = plt.figure(figsize=(15.5, 8.7), facecolor=BG)
    header = mpatches.Rectangle((0, 0.90), 1, 0.10, facecolor=NAVY, transform=fig.transFigure, zorder=0)
    amber_line = mpatches.Rectangle((0, 0.893), 1, 0.007, facecolor=AMBER, transform=fig.transFigure, zorder=1)
    fig.patches.extend([header, amber_line])
    fig.text(0.025, 0.945, "Vendor Risk, Unit Price Benchmark & Returns Analysis", fontsize=17, fontweight="bold", color="white", va="center")
    fig.text(0.025, 0.916, "Power BI Blueprint Preview (Page 2 of 2)  |  Min / Avg / Max / Latest Unit Price  |  Material Returns", fontsize=9.8, color="#CBD5E1", va="center")

    # Left: Normalized Min/Avg/Max/Latest Price Benchmark
    ax1 = fig.add_axes([0.19, 0.14, 0.42, 0.67], facecolor="white")
    p_grp = p2p.groupby("item_name")["unit_price_inr"].agg(["min", "mean", "max"]).reset_index()
    latest = p2p.sort_values("po_date").groupby("item_name").last()["unit_price_inr"].rename("latest").reset_index()
    p_grp = p_grp.merge(latest, on="item_name").sort_values("mean")
    y = np.arange(len(p_grp))
    ax1.hlines(y, p_grp["min"] / p_grp["mean"] * 100, p_grp["max"] / p_grp["mean"] * 100, color=SLATE, lw=3.0, alpha=0.5, label="Min–Max Spread")
    ax1.scatter(p_grp["min"] / p_grp["mean"] * 100, y, color=TEAL, s=55, zorder=3, label="Min Price")
    ax1.scatter(p_grp["max"] / p_grp["mean"] * 100, y, color=RED, s=55, zorder=3, label="Max Price")
    ax1.scatter(p_grp["latest"] / p_grp["mean"] * 100, y, color=AMBER, marker="D", s=65, zorder=4, label="Latest PO Price")
    ax1.axvline(100, color=NAVY, linestyle="--", lw=1.2, label="Avg (=100)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(p_grp["item_name"], fontsize=8.3, fontweight="bold")
    ax1.set_xlabel("Price Index (Item Avg = 100)", fontweight="bold")
    ax1.set_title("Unit Price Dispersion & Latest Rate Benchmark", fontsize=11, fontweight="bold", loc="left", pad=10, color=NAVY)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, frameon=True, fontsize=8)
    ax1.spines[["top", "right"]].set_visible(False)

    # Top Right: Top 8 Vendors by Return Value
    ax2 = fig.add_axes([0.69, 0.50, 0.28, 0.31], facecolor="white")
    r_top = ret.groupby("vendor_name")["return_amount_inr"].sum().sort_values(ascending=False).head(8).sort_values() / 1e5
    ax2.barh(r_top.index, r_top.values, color=RED, alpha=0.88, height=0.6)
    ax2.set_xlim(0, r_top.max() * 1.25)
    for i, v in enumerate(r_top.values):
        ax2.text(v + 0.8, i, f"{v:.1f}L", va="center", fontsize=8, fontweight="bold")
    ax2.set_title("Top 8 Vendors by Returns (INR Lakhs)", fontsize=10.5, fontweight="bold", loc="left", pad=8, color=NAVY)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.tick_params(labelsize=8)

    # Bottom Right: State-wise Spend
    ax3 = fig.add_axes([0.69, 0.12, 0.28, 0.28], facecolor="white")
    st_df = p2p.merge(tables["dim_project"], on="project_code").groupby("state")["line_total_inr"].sum().sort_values() / 1e7
    ax3.barh(st_df.index, st_df.values, color=TEAL, height=0.6)
    ax3.set_xlim(0, st_df.max() * 1.24)
    for i, v in enumerate(st_df.values):
        ax3.text(v + 1.2, i, f"{v:.1f} Cr", va="center", fontsize=8, fontweight="bold")
    ax3.set_title("Project Spend by State (INR Cr)", fontsize=10.5, fontweight="bold", loc="left", pad=8, color=NAVY)
    ax3.spines[["top", "right"]].set_visible(False)
    ax3.tick_params(labelsize=8)

    fig.savefig(PREVIEW_DIR / "page2_vendor_price_benchmark.png")
    plt.close(fig)


def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    tables = generate_star_schema()
    summary = render_page1_overview(tables)
    render_page2_price_and_returns(tables)
    with open(ROOT / "summary_metrics.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
