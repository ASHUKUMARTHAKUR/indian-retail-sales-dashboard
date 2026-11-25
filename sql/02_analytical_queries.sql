
-- 1. Executive KPI Summary
SELECT
    COUNT(order_id) AS total_orders,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales_amount), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(sales_amount), 2) AS avg_order_value,
    ROUND(SUM(return_flag) / NULLIF(COUNT(order_id), 0) * 100, 2) AS return_rate_pct,
    ROUND(AVG(customer_satisfaction), 2) AS avg_satisfaction_score,
    ROUND(AVG(days_to_ship), 2) AS avg_days_to_ship
FROM fact_sales;

-- 2. Monthly Revenue & Profit Trend with YTD Running Total and MoM Growth
WITH monthly_perf AS (
    SELECT
        d.year_num,
        d.month_num,
        d.month_name,
        COUNT(f.order_id) AS total_orders,
        ROUND(SUM(f.sales_amount), 2) AS monthly_revenue,
        ROUND(SUM(f.profit), 2) AS monthly_profit
    FROM fact_sales f
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_num, d.month_num, d.month_name
)
SELECT
    year_num,
    month_num,
    month_name,
    total_orders,
    monthly_revenue,
    monthly_profit,
    ROUND(
        SUM(monthly_revenue) OVER (
            PARTITION BY year_num
            ORDER BY month_num
            ROWS UNBOUNDED PRECEDING
        ),
        2
    ) AS ytd_running_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY year_num, month_num))
        / NULLIF(LAG(monthly_revenue) OVER (ORDER BY year_num, month_num), 0) * 100,
        2
    ) AS mom_growth_pct
FROM monthly_perf
ORDER BY year_num, month_num;

-- 3. Top 3 Revenue-Generating Products per Category (DENSE_RANK Window Function)
WITH product_metrics AS (
    SELECT
        p.product_category,
        p.product_name,
        COUNT(f.order_id) AS order_count,
        SUM(f.quantity) AS units_sold,
        ROUND(SUM(f.sales_amount), 2) AS total_revenue,
        ROUND(SUM(f.profit), 2) AS total_profit,
        ROUND(SUM(f.profit) / NULLIF(SUM(f.sales_amount), 0) * 100, 2) AS profit_margin_pct
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    GROUP BY p.product_category, p.product_name
),
ranked_products AS (
    SELECT
        product_category,
        product_name,
        order_count,
        units_sold,
        total_revenue,
        total_profit,
        profit_margin_pct,
        DENSE_RANK() OVER (
            PARTITION BY product_category
            ORDER BY total_revenue DESC
        ) AS category_rank
    FROM product_metrics
)
SELECT
    product_category,
    category_rank,
    product_name,
    order_count,
    units_sold,
    total_revenue,
    total_profit,
    profit_margin_pct
FROM ranked_products
WHERE category_rank <= 3
ORDER BY product_category, category_rank;

-- 4. Regional Revenue Contribution & Profitability Share
SELECT
    l.region,
    COUNT(DISTINCT l.city) AS active_cities,
    COUNT(f.order_id) AS total_orders,
    ROUND(SUM(f.sales_amount), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(SUM(f.profit) / NULLIF(SUM(f.sales_amount), 0) * 100, 2) AS profit_margin_pct,
    ROUND(
        SUM(f.sales_amount) / NULLIF(SUM(SUM(f.sales_amount)) OVER (), 0) * 100,
        2
    ) AS revenue_share_pct
FROM fact_sales f
JOIN dim_location l ON f.location_key = l.location_key
GROUP BY l.region
ORDER BY total_revenue DESC;

-- 5. Customer Age Group & Gender Cohort Performance
SELECT
    c.age_group,
    c.gender,
    COUNT(DISTINCT c.customer_id) AS unique_customers,
    COUNT(f.order_id) AS total_orders,
    ROUND(SUM(f.sales_amount), 2) AS total_revenue,
    ROUND(AVG(f.sales_amount), 2) AS avg_order_value,
    ROUND(SUM(f.return_flag) / NULLIF(COUNT(f.order_id), 0) * 100, 2) AS return_rate_pct,
    ROUND(AVG(f.customer_satisfaction), 2) AS avg_csat
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.age_group, c.gender
ORDER BY total_revenue DESC;

-- 6. Discount Band Impact on Margin & Return Rate
SELECT
    CASE
        WHEN discount_pct = 0 THEN '0% (No Discount)'
        WHEN discount_pct <= 0.10 THEN '1% - 10% (Low)'
        WHEN discount_pct <= 0.20 THEN '11% - 20% (Medium)'
        ELSE '20%+ (High)'
    END AS discount_band,
    COUNT(order_id) AS total_orders,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales_amount), 0) * 100, 2) AS profit_margin_pct,
    ROUND(SUM(return_flag) / NULLIF(COUNT(order_id), 0) * 100, 2) AS return_rate_pct
FROM fact_sales
GROUP BY
    CASE
        WHEN discount_pct = 0 THEN '0% (No Discount)'
        WHEN discount_pct <= 0.10 THEN '1% - 10% (Low)'
        WHEN discount_pct <= 0.20 THEN '11% - 20% (Medium)'
        ELSE '20%+ (High)'
    END
ORDER BY profit_margin_pct DESC;

-- 7. Payment Method & Order Status Breakdown
SELECT
    payment_method,
    order_status,
    COUNT(order_id) AS total_orders,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(AVG(shipping_cost), 2) AS avg_shipping_cost
FROM fact_sales
GROUP BY payment_method, order_status
ORDER BY payment_method, total_orders DESC;