"""
ETL Pipeline — Business Performance Dashboard
Ingests raw sales data, validates quality, applies transformations,
and outputs clean analytics-ready datasets.
"""

import pandas as pd
import numpy as np
import logging
import os
import json
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

BASE   = os.path.dirname(__file__)
DATA   = os.path.join(BASE, "data")
OUT    = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)

# ── 1. EXTRACT ─────────────────────────────────────────────────────────────────
def extract():
    log.info("EXTRACT ▸ Loading raw data files...")
    files = {
        "sales":    "sales_transactions.csv",
        "kpis":     "monthly_kpis.csv",
        "targets":  "targets_vs_actuals.csv",
        "employee": "employee_metrics.csv",
    }
    dfs = {}
    for key, fname in files.items():
        path = os.path.join(DATA, fname)
        dfs[key] = pd.read_csv(path)
        log.info(f"  Loaded {fname}: {len(dfs[key]):,} rows × {dfs[key].shape[1]} cols")
    return dfs


# ── 2. VALIDATE ────────────────────────────────────────────────────────────────
def validate(dfs):
    log.info("VALIDATE ▸ Running data quality checks...")
    report = {}
    for name, df in dfs.items():
        issues  = []
        null_pct = (df.isnull().sum() / len(df) * 100).round(2)
        nulls    = null_pct[null_pct > 0].to_dict()
        if nulls:
            issues.append(f"Nulls detected: {nulls}")

        if name == "sales":
            neg_rev = (df["revenue"] < 0).sum()
            if neg_rev > 0:
                issues.append(f"{neg_rev} negative revenue rows")
            dup = df["transaction_id"].duplicated().sum()
            if dup > 0:
                issues.append(f"{dup} duplicate transaction IDs")

        report[name] = {
            "rows":   len(df),
            "cols":   df.shape[1],
            "issues": issues if issues else ["✓ No issues"],
        }
        for issue in issues:
            log.warning(f"  [{name}] {issue}")

    log.info(f"  Quality report: {sum(len(v['issues']) for v in report.values())} checks run")
    return report


# ── 3. TRANSFORM ───────────────────────────────────────────────────────────────
def transform(dfs):
    log.info("TRANSFORM ▸ Applying business rules & enrichments...")
    sales = dfs["sales"].copy()

    # ── Parse dates
    sales["date"]       = pd.to_datetime(sales["date"])
    sales["week"]       = sales["date"].dt.isocalendar().week.astype(int)
    sales["day_of_week"]= sales["date"].dt.day_name()
    sales["is_weekend"] = sales["date"].dt.dayofweek >= 5

    # ── Revenue bands
    bins   = [0, 5_000, 15_000, 50_000, 150_000, float("inf")]
    labels = ["<5K", "5K–15K", "15K–50K", "50K–150K", "150K+"]
    sales["revenue_band"] = pd.cut(sales["revenue"], bins=bins, labels=labels)

    # ── YoY growth
    yearly = sales.groupby(["year", "region"])["revenue"].sum().reset_index()
    yearly = yearly.sort_values(["region", "year"])
    yearly["yoy_growth_pct"] = (
        yearly.groupby("region")["revenue"].pct_change() * 100
    ).round(2)

    # ── Rolling 3-month average per region
    monthly_region = (
        sales.groupby(["year", "month_num", "region"])["revenue"]
        .sum().reset_index()
    )
    monthly_region["date"] = pd.to_datetime(
        monthly_region["year"].astype(str) + "-" + monthly_region["month_num"].astype(str).str.zfill(2) + "-01"
    )
    monthly_region = monthly_region.sort_values(["region", "date"])
    monthly_region["rolling_3m_avg"] = (
        monthly_region.groupby("region")["revenue"]
        .transform(lambda x: x.rolling(3, min_periods=1).mean())
    ).round(2)

    # ── Product ranking
    product_rev  = sales.groupby("product")["revenue"].sum().sort_values(ascending=False).reset_index()
    product_rev["rank"] = range(1, len(product_rev) + 1)
    product_rev["revenue_share_pct"] = (product_rev["revenue"] / product_rev["revenue"].sum() * 100).round(2)

    # ── Cohort: new vs returning customers (simulate)
    sales["customer_id"] = (
        sales["sales_rep"].apply(lambda x: hash(x) % 5000)
        .astype(str).str.zfill(5)
        .apply(lambda x: f"CUST-{x}")
    )
    first_purchase = sales.groupby("customer_id")["date"].min().reset_index()
    first_purchase.columns = ["customer_id", "first_purchase_date"]
    sales = sales.merge(first_purchase, on="customer_id")
    sales["customer_type"] = np.where(
        sales["date"] == sales["first_purchase_date"], "New", "Returning"
    )

    log.info("  ✓ Date features engineered")
    log.info("  ✓ Revenue bands assigned")
    log.info("  ✓ YoY growth computed")
    log.info("  ✓ Rolling averages calculated")
    log.info("  ✓ Customer cohorts identified")

    return {
        "sales_clean":      sales,
        "yearly_growth":    yearly,
        "monthly_regional": monthly_region,
        "product_ranking":  product_rev,
        "targets":          dfs["targets"],
        "employee":         dfs["employee"],
        "kpis":             dfs["kpis"],
    }


# ── 4. LOAD ────────────────────────────────────────────────────────────────────
def load(transformed):
    log.info("LOAD ▸ Writing analytics-ready outputs...")
    mapping = {
        "sales_clean":      "clean_sales.csv",
        "yearly_growth":    "yearly_growth.csv",
        "monthly_regional": "monthly_regional.csv",
        "product_ranking":  "product_ranking.csv",
        "targets":          "targets_vs_actuals.csv",
        "employee":         "employee_metrics_clean.csv",
        "kpis":             "kpis_monthly.csv",
    }
    for key, fname in mapping.items():
        path = os.path.join(OUT, fname)
        transformed[key].to_csv(path, index=False)
        log.info(f"  Wrote {fname} ({len(transformed[key]):,} rows)")


# ── 5. SUMMARY ─────────────────────────────────────────────────────────────────
def summary(transformed):
    sales = transformed["sales_clean"]
    total_rev   = sales["revenue"].sum()
    total_txn   = len(sales)
    avg_margin  = sales["margin_pct"].mean()
    top_region  = sales.groupby("region")["revenue"].sum().idxmax()
    top_product = sales.groupby("product")["revenue"].sum().idxmax()

    print("\n" + "═" * 55)
    print("  BUSINESS PERFORMANCE — ETL SUMMARY")
    print("═" * 55)
    print(f"  Total Transactions : {total_txn:>12,}")
    print(f"  Total Revenue      : ${total_rev:>14,.2f}")
    print(f"  Avg Gross Margin   : {avg_margin:>11.1f}%")
    print(f"  Top Region         : {top_region}")
    print(f"  Top Product        : {top_product}")
    print("═" * 55 + "\n")


# ── MAIN ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    raw         = extract()
    qa_report   = validate(raw)
    transformed = transform(raw)
    load(transformed)
    summary(transformed)
    log.info("✅ ETL pipeline complete. Outputs in /outputs/")
