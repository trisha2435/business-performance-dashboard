"""
Business Performance Dashboard — Analysis & Visualization
Reproduces all KPIs, charts, and governance reports.
Run after etl_pipeline.py.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")

BASE = os.path.dirname(__file__)
OUT  = os.path.join(BASE, "outputs")
VIZ  = os.path.join(BASE, "dashboards")
os.makedirs(VIZ, exist_ok=True)

# ── Palette ────────────────────────────────────────────────────────────────────
COLORS = {
    "primary":   "#1B4F72",
    "secondary": "#2980B9",
    "accent":    "#E74C3C",
    "success":   "#27AE60",
    "warning":   "#F39C12",
    "neutral":   "#BDC3C7",
    "bg":        "#F8FAFC",
    "dark":      "#1C2833",
}
PALETTE = [COLORS["primary"], COLORS["secondary"], COLORS["accent"],
           COLORS["success"], COLORS["warning"], "#8E44AD", "#16A085", "#D35400"]

plt.rcParams.update({
    "font.family":       "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.facecolor":    COLORS["bg"],
    "figure.facecolor":  "white",
    "axes.grid":         True,
    "grid.alpha":        0.35,
    "grid.color":        "#CBD5E0",
})


# ── Load Data ──────────────────────────────────────────────────────────────────
def load_data():
    sales    = pd.read_csv(os.path.join(OUT, "clean_sales.csv"),      parse_dates=["date"])
    monthly  = pd.read_csv(os.path.join(OUT, "kpis_monthly.csv"))
    targets  = pd.read_csv(os.path.join(OUT, "targets_vs_actuals.csv"))
    products = pd.read_csv(os.path.join(OUT, "product_ranking.csv"))
    employee = pd.read_csv(os.path.join(OUT, "employee_metrics_clean.csv"), parse_dates=["date"])
    return sales, monthly, targets, products, employee


# ── Chart 1: Executive KPI Dashboard ──────────────────────────────────────────
def plot_executive_dashboard(sales):
    fig = plt.figure(figsize=(20, 12), facecolor=COLORS["dark"])
    fig.suptitle("Business Performance Dashboard — Executive View",
                 color="white", fontsize=22, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(3, 4, figure=fig, hspace=0.45, wspace=0.35)

    # KPI tiles
    kpi_data = [
        ("Total Revenue",  f"${sales['revenue'].sum() / 1e6:.1f}M",  COLORS["secondary"]),
        ("Total Profit",   f"${sales['profit'].sum()  / 1e6:.1f}M",  COLORS["success"]),
        ("Avg Margin",     f"{sales['margin_pct'].mean():.1f}%",      COLORS["warning"]),
        ("Transactions",   f"{len(sales):,}",                         COLORS["accent"]),
    ]
    for i, (label, val, color) in enumerate(kpi_data):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor(color)
        ax.text(0.5, 0.6, val,   ha="center", va="center", fontsize=26, fontweight="bold", color="white", transform=ax.transAxes)
        ax.text(0.5, 0.2, label, ha="center", va="center", fontsize=11, color="white",     transform=ax.transAxes)
        ax.axis("off")

    # Monthly Revenue Trend
    ax2 = fig.add_subplot(gs[1, :2])
    monthly_rev = sales.groupby("date")["revenue"].sum().resample("ME").sum()
    ax2.fill_between(monthly_rev.index, monthly_rev.values, alpha=0.3, color=COLORS["secondary"])
    ax2.plot(monthly_rev.index, monthly_rev.values, color=COLORS["secondary"], linewidth=2.5)
    ax2.set_title("Monthly Revenue Trend", color="white", fontsize=13, pad=8)
    ax2.tick_params(colors="white")
    ax2.set_facecolor("#253245")
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1e6:.1f}M"))
    for spine in ax2.spines.values():
        spine.set_color("#3A4F6A")

    # Revenue by Region
    ax3 = fig.add_subplot(gs[1, 2:])
    region_rev = sales.groupby("region")["revenue"].sum().sort_values()
    bars = ax3.barh(region_rev.index, region_rev.values, color=PALETTE[:len(region_rev)])
    ax3.set_title("Revenue by Region", color="white", fontsize=13, pad=8)
    ax3.tick_params(colors="white")
    ax3.set_facecolor("#253245")
    ax3.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1e6:.0f}M"))
    for spine in ax3.spines.values():
        spine.set_color("#3A4F6A")

    # Revenue by Segment
    ax4 = fig.add_subplot(gs[2, :2])
    seg_rev = sales.groupby(["year", "segment"])["revenue"].sum().reset_index()
    seg_pivot = seg_rev.pivot(index="year", columns="segment", values="revenue")
    seg_pivot.plot(kind="bar", ax=ax4, color=PALETTE[:4], edgecolor="none", width=0.7)
    ax4.set_title("Revenue by Segment (YoY)", color="white", fontsize=13, pad=8)
    ax4.tick_params(colors="white", axis="both")
    ax4.set_facecolor("#253245")
    ax4.set_xlabel("")
    ax4.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1e6:.0f}M"))
    ax4.legend(facecolor="#1C2833", labelcolor="white", framealpha=0.8, fontsize=9)
    for spine in ax4.spines.values():
        spine.set_color("#3A4F6A")

    # Channel Mix
    ax5 = fig.add_subplot(gs[2, 2:])
    ch_rev = sales.groupby("channel")["revenue"].sum()
    wedge_props = dict(width=0.5, edgecolor="#1C2833", linewidth=2)
    ax5.pie(ch_rev.values, labels=ch_rev.index, autopct="%1.1f%%",
            colors=PALETTE[:len(ch_rev)], pctdistance=0.75,
            wedgeprops=wedge_props, textprops={"color": "white", "fontsize": 9})
    ax5.set_title("Revenue by Channel", color="white", fontsize=13, pad=8)
    ax5.set_facecolor("#253245")

    path = os.path.join(VIZ, "01_executive_dashboard.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=COLORS["dark"])
    plt.close()
    print(f"  Saved: {path}")


# ── Chart 2: Target vs Actuals ─────────────────────────────────────────────────
def plot_targets(targets):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle("Quarterly Target Attainment", fontsize=16, fontweight="bold")

    df = targets.copy()
    df["label"] = df["year"].astype(str) + " " + df["quarter"]

    ax = axes[0]
    agg = df.groupby("label")[["actual_revenue", "target_revenue"]].sum().tail(12)
    x   = range(len(agg))
    ax.bar([i - 0.2 for i in x], agg["target_revenue"] / 1e6, 0.4,
           label="Target", color=COLORS["neutral"], edgecolor="white")
    ax.bar([i + 0.2 for i in x], agg["actual_revenue"] / 1e6, 0.4,
           label="Actual", color=COLORS["primary"], edgecolor="white")
    ax.set_xticks(list(x))
    ax.set_xticklabels(agg.index, rotation=45, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${v:.0f}M"))
    ax.set_title("Target vs Actual Revenue (All Regions)")
    ax.legend()

    ax2 = axes[1]
    status_counts = df["status"].value_counts()
    colors = {"Exceeded": COLORS["success"], "On Track": COLORS["secondary"], "At Risk": COLORS["accent"]}
    bar_colors = [colors.get(s, COLORS["neutral"]) for s in status_counts.index]
    ax2.bar(status_counts.index, status_counts.values, color=bar_colors, edgecolor="white", width=0.5)
    ax2.set_title("Attainment Status Distribution")
    ax2.set_ylabel("Number of Quarter-Region Pairs")
    for bar, val in zip(ax2.patches, status_counts.values):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                 str(val), ha="center", va="bottom", fontweight="bold")

    plt.tight_layout()
    path = os.path.join(VIZ, "02_target_attainment.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── Chart 3: Product Performance ──────────────────────────────────────────────
def plot_products(products, sales):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle("Product Performance Analysis", fontsize=16, fontweight="bold")

    ax = axes[0]
    ax.barh(products["product"][::-1], products["revenue"][::-1] / 1e6,
            color=PALETTE[:len(products)], edgecolor="white")
    ax.set_xlabel("Revenue ($ Millions)")
    ax.set_title("Revenue by Product")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:.0f}M"))
    for i, (_, row) in enumerate(products[::-1].iterrows()):
        ax.text(row["revenue"] / 1e6 + 0.1, i, f"  #{row['rank']}", va="center", fontsize=9)

    ax2 = axes[1]
    prod_qtr = (
        sales.groupby(["quarter", "product"])["revenue"]
        .sum().reset_index()
    )
    top5 = products["product"].head(5).tolist()
    for i, prod in enumerate(top5):
        subset = prod_qtr[prod_qtr["product"] == prod]
        ax2.plot(subset["quarter"], subset["revenue"] / 1e6,
                 marker="o", linewidth=2, label=prod, color=PALETTE[i])
    ax2.set_title("Top 5 Products — Quarterly Revenue")
    ax2.set_ylabel("Revenue ($ Millions)")
    ax2.legend(loc="upper left", fontsize=9)
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:.0f}M"))

    plt.tight_layout()
    path = os.path.join(VIZ, "03_product_performance.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── Chart 4: Governance & Data Quality ────────────────────────────────────────
def plot_governance(sales):
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("Data Governance & Quality Metrics", fontsize=16, fontweight="bold")

    # Completeness
    null_pct = (sales.isnull().sum() / len(sales) * 100).sort_values(ascending=False).head(10)
    axes[0].barh(null_pct.index, null_pct.values,
                 color=[COLORS["accent"] if v > 5 else COLORS["success"] for v in null_pct.values])
    axes[0].set_title("Field Completeness (% Null)")
    axes[0].set_xlabel("% Null Values")
    axes[0].axvline(5, color=COLORS["warning"], linestyle="--", label="5% threshold")
    axes[0].legend()

    # Margin distribution
    axes[1].hist(sales["margin_pct"], bins=40, color=COLORS["primary"], edgecolor="white", alpha=0.85)
    axes[1].axvline(sales["margin_pct"].mean(), color=COLORS["accent"],
                    linestyle="--", linewidth=2, label=f"Mean: {sales['margin_pct'].mean():.1f}%")
    axes[1].set_title("Gross Margin Distribution")
    axes[1].set_xlabel("Margin %")
    axes[1].legend()

    # Revenue by deal size
    deal_rev = sales.groupby("deal_size")["revenue"].sum()
    axes[2].pie(deal_rev.values, labels=deal_rev.index, autopct="%1.1f%%",
                colors=[COLORS["primary"], COLORS["secondary"], COLORS["success"]],
                wedgeprops=dict(edgecolor="white", linewidth=2))
    axes[2].set_title("Revenue by Deal Size")

    plt.tight_layout()
    path = os.path.join(VIZ, "04_governance_quality.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── Chart 5: Employee KPIs ─────────────────────────────────────────────────────
def plot_employee(employee):
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle("People & Operations Metrics", fontsize=16, fontweight="bold")

    depts = employee["department"].unique()[:6]

    # Headcount over time
    for dept in depts:
        sub = employee[employee["department"] == dept].sort_values("date")
        axes[0, 0].plot(sub["date"], sub["headcount"], linewidth=2, label=dept)
    axes[0, 0].set_title("Headcount by Department")
    axes[0, 0].legend(fontsize=8, ncol=2)

    # Attrition
    agg = employee.groupby("department")["attrition_rate"].mean().sort_values(ascending=False)
    axes[0, 1].bar(agg.index, agg.values * 100,
                   color=[COLORS["accent"] if v > 0.05 else COLORS["success"] for v in agg.values])
    axes[0, 1].set_title("Avg Attrition Rate by Department")
    axes[0, 1].set_ylabel("%")
    axes[0, 1].tick_params(axis="x", rotation=30)

    # Engagement
    eng = employee.groupby("date")["engagement_score"].mean()
    axes[1, 0].fill_between(eng.index, eng.values, alpha=0.25, color=COLORS["secondary"])
    axes[1, 0].plot(eng.index, eng.values, color=COLORS["secondary"], linewidth=2)
    axes[1, 0].set_title("Avg Employee Engagement Score")
    axes[1, 0].set_ylim(50, 100)

    # Training hours
    tr = employee.groupby("department")["training_hours"].mean().sort_values()
    axes[1, 1].barh(tr.index, tr.values, color=COLORS["primary"])
    axes[1, 1].set_title("Avg Training Hours by Department")
    axes[1, 1].set_xlabel("Hours")

    plt.tight_layout()
    path = os.path.join(VIZ, "05_employee_metrics.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Loading data...")
    sales, monthly, targets, products, employee = load_data()

    print("Generating dashboards...")
    plot_executive_dashboard(sales)
    plot_targets(targets)
    plot_products(products, sales)
    plot_governance(sales)
    plot_employee(employee)

    print(f"\n✅ All 5 dashboard charts saved to /dashboards/")
    print("   Open the PNG files to preview, or use the Tableau .twb files for interactive dashboards.")
