-- ============================================================
--  Business Performance Dashboard — SQL Analytics Queries
--  Compatible with: SQLite · PostgreSQL · DuckDB
-- ============================================================

-- ── 1. Executive KPI Summary ─────────────────────────────────
SELECT
    year,
    quarter,
    SUM(revenue)                                     AS total_revenue,
    SUM(profit)                                      AS total_profit,
    ROUND(AVG(margin_pct), 2)                        AS avg_margin_pct,
    COUNT(*)                                         AS total_transactions,
    ROUND(AVG(satisfaction_score), 2)                AS avg_csat,
    SUM(units_sold)                                  AS total_units
FROM sales_transactions
GROUP BY year, quarter
ORDER BY year, quarter;


-- ── 2. Revenue by Region & Segment ──────────────────────────
SELECT
    region,
    segment,
    SUM(revenue)                                     AS total_revenue,
    ROUND(SUM(revenue) * 100.0 /
          SUM(SUM(revenue)) OVER (), 2)              AS revenue_share_pct,
    COUNT(*)                                         AS deals,
    ROUND(AVG(revenue), 2)                           AS avg_deal_size
FROM sales_transactions
GROUP BY region, segment
ORDER BY total_revenue DESC;


-- ── 3. Month-over-Month Revenue Growth ──────────────────────
WITH monthly AS (
    SELECT
        year,
        month_num,
        SUM(revenue) AS monthly_revenue
    FROM sales_transactions
    GROUP BY year, month_num
),
with_lag AS (
    SELECT *,
        LAG(monthly_revenue) OVER (ORDER BY year, month_num) AS prev_month_revenue
    FROM monthly
)
SELECT
    year,
    month_num,
    monthly_revenue,
    prev_month_revenue,
    ROUND((monthly_revenue - prev_month_revenue) * 100.0
          / NULLIF(prev_month_revenue, 0), 2)        AS mom_growth_pct
FROM with_lag
ORDER BY year, month_num;


-- ── 4. Top 10 Products by Revenue ────────────────────────────
SELECT
    product,
    SUM(revenue)                                     AS total_revenue,
    SUM(profit)                                      AS total_profit,
    ROUND(AVG(margin_pct), 2)                        AS avg_margin,
    COUNT(*)                                         AS transactions,
    ROUND(SUM(revenue) * 100.0 /
          (SELECT SUM(revenue) FROM sales_transactions), 2) AS revenue_share_pct
FROM sales_transactions
GROUP BY product
ORDER BY total_revenue DESC
LIMIT 10;


-- ── 5. Sales Channel Effectiveness ──────────────────────────
SELECT
    channel,
    COUNT(*)                                         AS total_deals,
    SUM(revenue)                                     AS total_revenue,
    ROUND(AVG(revenue), 2)                           AS avg_revenue_per_deal,
    ROUND(AVG(satisfaction_score), 2)               AS avg_satisfaction,
    ROUND(AVG(margin_pct), 2)                        AS avg_margin_pct,
    SUM(CASE WHEN is_renewal = 'True' THEN 1 ELSE 0 END) AS renewals
FROM sales_transactions
GROUP BY channel
ORDER BY total_revenue DESC;


-- ── 6. Quarterly Target Attainment ───────────────────────────
SELECT
    t.year,
    t.quarter,
    t.region,
    t.segment,
    ROUND(t.actual_revenue,  2)                      AS actual_revenue,
    ROUND(t.target_revenue,  2)                      AS target_revenue,
    ROUND(t.attainment_pct,  2)                      AS attainment_pct,
    t.status,
    ROUND(t.actual_revenue - t.target_revenue, 2)    AS variance
FROM targets_vs_actuals t
ORDER BY t.year, t.quarter, t.attainment_pct DESC;


-- ── 7. Customer Cohort Analysis (New vs Returning) ───────────
SELECT
    year,
    quarter,
    customer_type,
    COUNT(DISTINCT customer_id)                      AS unique_customers,
    SUM(revenue)                                     AS total_revenue,
    ROUND(AVG(revenue), 2)                           AS avg_revenue_per_customer
FROM (
    SELECT
        year,
        quarter,
        customer_id,
        revenue,
        CASE WHEN date = first_purchase_date THEN 'New' ELSE 'Returning' END AS customer_type
    FROM sales_transactions
    -- NOTE: first_purchase_date added by ETL pipeline
) sub
GROUP BY year, quarter, customer_type
ORDER BY year, quarter;


-- ── 8. Governance — Data Quality Report ─────────────────────
SELECT
    'sales_transactions'                             AS table_name,
    COUNT(*)                                         AS total_rows,
    SUM(CASE WHEN revenue IS NULL THEN 1 ELSE 0 END) AS null_revenue,
    SUM(CASE WHEN revenue < 0    THEN 1 ELSE 0 END)  AS negative_revenue,
    SUM(CASE WHEN profit  < 0    THEN 1 ELSE 0 END)  AS negative_profit,
    COUNT(*) - COUNT(DISTINCT transaction_id)        AS duplicate_txn_ids,
    ROUND(MIN(revenue), 2)                           AS min_revenue,
    ROUND(MAX(revenue), 2)                           AS max_revenue,
    ROUND(AVG(revenue), 2)                           AS avg_revenue
FROM sales_transactions;


-- ── 9. Regional YoY Comparison ───────────────────────────────
WITH yearly_rev AS (
    SELECT
        region,
        year,
        SUM(revenue) AS revenue
    FROM sales_transactions
    GROUP BY region, year
)
SELECT
    curr.region,
    curr.year,
    ROUND(curr.revenue, 2)                           AS current_revenue,
    ROUND(prev.revenue, 2)                           AS prior_revenue,
    ROUND((curr.revenue - prev.revenue) * 100.0
          / NULLIF(prev.revenue, 0), 2)              AS yoy_growth_pct
FROM yearly_rev curr
LEFT JOIN yearly_rev prev
    ON curr.region = prev.region
   AND curr.year   = prev.year + 1
ORDER BY curr.region, curr.year;


-- ── 10. Self-Service Analytics: Flexible Drill-Down View ────
-- Parameterised query — replace :region, :year, :segment as needed
SELECT
    date,
    region,
    segment,
    channel,
    product,
    revenue,
    profit,
    margin_pct,
    satisfaction_score,
    deal_size
FROM sales_transactions
WHERE 1=1
  AND (:region  IS NULL OR region  = :region)
  AND (:year    IS NULL OR year    = :year)
  AND (:segment IS NULL OR segment = :segment)
ORDER BY date DESC
LIMIT 1000;
