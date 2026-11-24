# Business Problem Statement & KPI Definitions

## Problem Statement
The retail store handles daily orders across 5 Indian regions (North, South, East, West, and Central) which covers 20 cities and 42 products across 7 categories. Currently, the raw sales log (4,310 records) has missing values, duplicate order entries, inconsistent date formats, and messy text labels, which makes it difficult to calculate accurate revenue and profit numbers. 

In this project, the raw CSV data is validated and cleaned using Python, structured into a Star Schema inside Oracle Database, and connected to Power BI. The final dashboard will help managers track monthly revenue growth, compare category-wise profit margins, identify high-return products, and monitor shipping delays across cities.

## Key Performance Indicators (KPIs)

1. **Total Revenue (Sales Amount)**
   - **Formula:** `SUM(sales_amount)`
   - **Purpose:** It measures the total money generated from valid retail orders.

2. **Total Profit**
   - **Formula:** `SUM(profit)`
   - **Purpose:** It shows actual earnings after product costs and discounts.

3. **Profit Margin (%)**
   - **Formula:** `(Total Profit / Total Revenue) * 100`
   - **Purpose:** It helps compare which product categories and regions generate higher profit per rupee of sales.

4. **Total Orders**
   - **Formula:** `COUNT(DISTINCT order_id)`
   - **Purpose:** It tracks total unique customer orders after removing duplicate entries.

5. **Average Order Value (AOV)**
   - **Formula:** `Total Revenue / Total Orders`
   - **Purpose:** It shows the average amount spent per order.

6. **Return Rate (%)**
   - **Formula:** `(Count of orders with return_flag = True / Total Orders) * 100`
   - **Purpose:** It identifies products or cities facing frequent customer returns.

7. **Average Shipping Time (Days)**
   - **Formula:** `AVG(days_to_ship)`
   - **Purpose:** It tracks delivery speed and highlights shipping delays across regions. 