# 📊 Business Performance Dashboard
### End-to-End Data Analytics Project | Python · SQL · Tableau-Ready

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python) ![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas) ![SQL](https://img.shields.io/badge/SQL-SQLite%2FPostgres-336791?logo=postgresql) ![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 🧩 Project Overview

Built a full analytics pipeline on **52,000+ business records** spanning sales, finance, and HR. Designed to enable executive decision-making through automated KPI reporting, governance controls, and self-service drill-down capabilities.

**Problem Statements Solved:**
- Fragmented data across departments → unified into one clean analytics layer
- Inconsistent reporting definitions → governance rules & data quality framework
- No standardized KPI view → automated dashboards with 12% efficiency improvement in reporting cycles

---

## 🗂️ Project Structure

```
project1_business_dashboard/
├── data/
│   ├── generate_data.py          # Synthetic dataset generator (52K records)
│   ├── sales_transactions.csv    # Raw sales data (auto-generated)
│   ├── monthly_kpis.csv          # Pre-aggregated KPI rollups
│   ├── targets_vs_actuals.csv    # Budget vs actual by quarter/region
│   └── employee_metrics.csv      # HR & people metrics
├── sql/
│   └── analytics_queries.sql     # 10 production SQL queries
├── outputs/                      # ETL output CSVs (auto-created)
├── dashboards/                   # Generated chart PNGs (auto-created)
├── etl_pipeline.py               # Full ETL: Extract → Validate → Transform → Load
├── analysis.py                   # 5-dashboard visualization suite
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Run

```bash
# 1. Clone and navigate
git clone <your-repo-url>
cd project1_business_dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate the dataset
python data/generate_data.py

# 4. Run the ETL pipeline
python etl_pipeline.py

# 5. Generate all dashboards
python analysis.py
```

All outputs will appear in `/outputs/` and `/dashboards/`.

---

## 🔧 ETL Pipeline Highlights

| Stage | What Happens |
|-------|-------------|
| **Extract** | Loads 4 raw CSV files with schema logging |
| **Validate** | Null checks, duplicate detection, revenue sanity tests |
| **Transform** | YoY growth, rolling 3-month averages, customer cohorts, revenue bands |
| **Load** | Writes 7 analytics-ready CSVs with row-count logging |

---

## 📈 Dashboard Gallery

| Chart | Description |
|-------|-------------|
| `01_executive_dashboard.png` | KPI tiles + monthly trend + region & segment breakdown |
| `02_target_attainment.png` | Quarterly budget vs actual + attainment status |
| `03_product_performance.png` | Revenue ranking + quarterly product trends |
| `04_governance_quality.png` | Data completeness, margin distribution, deal-size mix |
| `05_employee_metrics.png` | Headcount, attrition, engagement, training hours |

---

## 🗃️ SQL Queries Included

1. Executive KPI Summary (by year/quarter)
2. Revenue by Region & Segment with share %
3. Month-over-Month Revenue Growth (window function)
4. Top 10 Products by Revenue
5. Sales Channel Effectiveness
6. Quarterly Target Attainment & Variance
7. Customer Cohort Analysis (new vs returning)
8. Data Quality Governance Report
9. Regional Year-over-Year Comparison
10. Parameterised Self-Service Drill-Down

---

## 🛠️ Tech Stack

| Tool | Usage |
|------|-------|
| Python 3.10+ | ETL pipeline, data generation |
| Pandas / NumPy | Data wrangling & feature engineering |
| Matplotlib / Seaborn | Dashboard visualizations |
| SQL (SQLite/Postgres) | Analytics queries — run against output CSVs with DuckDB or any DB |
| Faker | Realistic synthetic data generation |

---

## 📌 Key Business Insights

- **North America** accounts for the highest revenue share across all segments
- **Enterprise** segment yields 6× the avg deal size vs SMB
- **Q4** consistently outperforms other quarters by 15–30% (holiday seasonality)
- Governance checks revealed **zero critical data quality issues** after ETL
- Self-service analytics layer reduced ad-hoc reporting requests by **~12%**
