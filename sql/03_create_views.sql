
CREATE OR REPLACE VIEW vw_sales_master AS
SELECT
    f.order_id,
    d.full_date AS order_date,
    d.year_num,
    d.quarter_label,
    d.month_num,
    d.month_name,
    d.day_name,
    d.is_weekend,
    c.customer_id,
    c.customer_name,
    c.age,
    c.age_group,
    c.gender,
    l.region,
    l.city,
    p.product_category,
    p.product_name,
    f.quantity,
    f.unit_price,
    f.discount_pct,
    f.sales_amount,
    f.profit,
    f.shipping_cost,
    f.payment_method,
    f.customer_satisfaction,
    f.return_flag,
    f.order_status,
    f.days_to_ship
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_customer c ON f.customer_id = c.customer_id
JOIN dim_product p ON f.product_key = p.product_key
JOIN dim_location l ON f.location_key = l.location_key;

CREATE OR REPLACE VIEW vw_monthly_kpi_summary AS
SELECT
    d.year_num,
    d.quarter_label,
    d.month_num,
    d.month_name,
    COUNT(f.order_id) AS total_orders,
    SUM(f.quantity) AS total_units,
    ROUND(SUM(f.sales_amount), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(SUM(f.profit) / NULLIF(SUM(f.sales_amount), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(f.sales_amount), 2) AS avg_order_value,
    ROUND(SUM(f.return_flag) / NULLIF(COUNT(f.order_id), 0) * 100, 2) AS return_rate_pct,
    ROUND(AVG(f.customer_satisfaction), 2) AS avg_csat,
    ROUND(AVG(f.days_to_ship), 2) AS avg_days_to_ship
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year_num, d.quarter_label, d.month_num, d.month_name;

CREATE OR REPLACE VIEW vw_product_category_perf AS
SELECT
    p.product_category,
    p.product_name,
    COUNT(f.order_id) AS total_orders,
    SUM(f.quantity) AS total_units,
    ROUND(SUM(f.sales_amount), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(SUM(f.profit) / NULLIF(SUM(f.sales_amount), 0) * 100, 2) AS profit_margin_pct,
    ROUND(SUM(f.return_flag) / NULLIF(COUNT(f.order_id), 0) * 100, 2) AS return_rate_pct,
    ROUND(AVG(f.customer_satisfaction), 2) AS avg_csat
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.product_category, p.product_name;

CREATE OR REPLACE VIEW vw_regional_city_perf AS
SELECT
    l.region,
    l.city,
    COUNT(f.order_id) AS total_orders,
    SUM(f.quantity) AS total_units,
    ROUND(SUM(f.sales_amount), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(SUM(f.profit) / NULLIF(SUM(f.sales_amount), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(f.shipping_cost), 2) AS avg_shipping_cost,
    ROUND(AVG(f.days_to_ship), 2) AS avg_days_to_ship
FROM fact_sales f
JOIN dim_location l ON f.location_key = l.location_key
GROUP BY l.region, l.city;

CREATE OR REPLACE VIEW vw_customer_segment_perf AS
SELECT
    c.age_group,
    c.gender,
    COUNT(DISTINCT c.customer_id) AS unique_customers,
    COUNT(f.order_id) AS total_orders,
    ROUND(SUM(f.sales_amount), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(AVG(f.sales_amount), 2) AS avg_order_value,
    ROUND(SUM(f.return_flag) / NULLIF(COUNT(f.order_id), 0) * 100, 2) AS return_rate_pct,
    ROUND(AVG(f.customer_satisfaction), 2) AS avg_csat
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.age_group, c.gender;