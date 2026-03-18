"""
Dataset Generator — Business Performance Dashboard
Generates 50,000+ realistic business records across sales, finance, and operations.
"""
import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

fake = Faker()
np.random.seed(42)
random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__))

# ── Config ────────────────────────────────────────────────────────────────────
REGIONS      = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East & Africa"]
SEGMENTS     = ["Enterprise", "Mid-Market", "SMB", "Startup"]
CHANNELS     = ["Direct Sales", "Partner", "Online", "Reseller", "Marketplace"]
PRODUCTS     = ["Analytics Pro", "Data Suite", "Insight Engine", "Report Builder", "Dashboard Plus",
                "Query Accelerator", "Viz Studio", "Pipeline Manager", "AI Forecast", "Integration Hub"]
INDUSTRIES   = ["Finance", "Healthcare", "Retail", "Manufacturing", "Technology",
                "Education", "Government", "Logistics", "Media", "Energy"]
QUARTERS     = ["Q1", "Q2", "Q3", "Q4"]

START_DATE   = datetime(2023, 1, 1)
END_DATE     = datetime(2025, 12, 31)
N_RECORDS    = 52_000


def random_date(start, end):
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def generate_sales_data():
    print("Generating sales transactions...")
    records = []
    for i in range(N_RECORDS):
        date        = random_date(START_DATE, END_DATE)
        region      = random.choice(REGIONS)
        segment     = random.choice(SEGMENTS)
        channel     = random.choice(CHANNELS)
        product     = random.choice(PRODUCTS)
        industry    = random.choice(INDUSTRIES)

        # Realistic revenue with segment-based scaling
        base_rev = {"Enterprise": 45000, "Mid-Market": 15000, "SMB": 5000, "Startup": 2000}[segment]
        revenue  = round(np.random.lognormal(np.log(base_rev), 0.5), 2)
        cost     = round(revenue * random.uniform(0.35, 0.60), 2)
        profit   = round(revenue - cost, 2)
        margin   = round((profit / revenue) * 100, 2)
        units    = random.randint(1, 50 if segment == "Enterprise" else 10)

        # Seasonality boost in Q4
        if date.month in [10, 11, 12]:
            revenue = round(revenue * random.uniform(1.1, 1.3), 2)

        records.append({
            "transaction_id":  f"TXN-{i+1:06d}",
            "date":            date.strftime("%Y-%m-%d"),
            "year":            date.year,
            "quarter":         f"Q{(date.month - 1) // 3 + 1}",
            "month":           date.strftime("%B"),
            "month_num":       date.month,
            "region":          region,
            "country":         fake.country(),
            "segment":         segment,
            "channel":         channel,
            "product":         product,
            "industry":        industry,
            "sales_rep":       fake.name(),
            "revenue":         revenue,
            "cost":            cost,
            "profit":          profit,
            "margin_pct":      margin,
            "units_sold":      units,
            "deal_size":       "Large" if revenue > 50000 else "Medium" if revenue > 10000 else "Small",
            "is_renewal":      random.choice([True, False]),
            "satisfaction_score": round(random.uniform(3.0, 5.0), 1),
        })
    return pd.DataFrame(records)


def generate_monthly_kpis(sales_df):
    print("Generating monthly KPI rollups...")
    monthly = (
        sales_df.groupby(["year", "month_num", "region", "segment"])
        .agg(
            total_revenue    = ("revenue",            "sum"),
            total_profit     = ("profit",             "sum"),
            total_cost       = ("cost",               "sum"),
            transactions     = ("transaction_id",     "count"),
            avg_deal_size    = ("revenue",            "mean"),
            avg_satisfaction = ("satisfaction_score", "mean"),
            units_sold       = ("units_sold",         "sum"),
        )
        .reset_index()
    )
    monthly["margin_pct"]  = (monthly["total_profit"] / monthly["total_revenue"] * 100).round(2)
    monthly["avg_revenue_per_txn"] = (monthly["total_revenue"] / monthly["transactions"]).round(2)
    monthly["date"]        = pd.to_datetime(
        monthly["year"].astype(str) + "-" + monthly["month_num"].astype(str).str.zfill(2) + "-01"
    )
    return monthly.sort_values("date").reset_index(drop=True)


def generate_targets(sales_df):
    print("Generating targets vs actuals...")
    actuals = (
        sales_df.groupby(["year", "quarter", "region", "segment"])
        ["revenue"].sum().reset_index(name="actual_revenue")
    )
    actuals["target_revenue"] = (actuals["actual_revenue"] * np.random.uniform(0.90, 1.20, len(actuals))).round(2)
    actuals["attainment_pct"] = (actuals["actual_revenue"] / actuals["target_revenue"] * 100).round(2)
    actuals["status"]         = actuals["attainment_pct"].apply(
        lambda x: "Exceeded" if x >= 100 else "On Track" if x >= 90 else "At Risk"
    )
    return actuals


def generate_employee_metrics():
    print("Generating employee/HR metrics...")
    records = []
    depts   = ["Sales", "Engineering", "Marketing", "Finance", "Operations", "HR", "Product", "Legal"]
    for dept in depts:
        headcount = random.randint(20, 200)
        for m in pd.date_range("2023-01", "2025-12", freq="MS"):
            headcount += random.randint(-3, 6)
            headcount  = max(10, headcount)
            records.append({
                "date":             m.strftime("%Y-%m-%d"),
                "department":       dept,
                "headcount":        headcount,
                "attrition_rate":   round(random.uniform(0.01, 0.08), 4),
                "avg_performance":  round(random.uniform(3.2, 4.8), 2),
                "training_hours":   round(random.uniform(5, 40), 1),
                "engagement_score": round(random.uniform(60, 95), 1),
                "open_reqs":        random.randint(0, 15),
            })
    return pd.DataFrame(records)


if __name__ == "__main__":
    sales_df    = generate_sales_data()
    monthly_df  = generate_monthly_kpis(sales_df)
    targets_df  = generate_targets(sales_df)
    employee_df = generate_employee_metrics()

    sales_df.to_csv(   f"{OUTPUT_DIR}/sales_transactions.csv",  index=False)
    monthly_df.to_csv( f"{OUTPUT_DIR}/monthly_kpis.csv",        index=False)
    targets_df.to_csv( f"{OUTPUT_DIR}/targets_vs_actuals.csv",  index=False)
    employee_df.to_csv(f"{OUTPUT_DIR}/employee_metrics.csv",    index=False)

    print(f"\n✅ Generated {len(sales_df):,} sales records")
    print(f"✅ Monthly KPIs: {len(monthly_df):,} rows")
    print(f"✅ Targets:      {len(targets_df):,} rows")
    print(f"✅ HR Metrics:   {len(employee_df):,} rows")
    print(f"\nFiles saved to: {OUTPUT_DIR}")
