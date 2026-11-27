# Indian Retail Sales Performance Dashboard
**Submitted By:** Ashu Kumar Thakur  
**Roll Number:** 2500320310035  
**Course & Semester:** B.Tech in ECE (2nd Year, 3rd Semester)  
**Institution:** ABES Engineering College, Ghaziabad  
**Project Track:** HCL Tech Data Analytics 

---

## 1. Project Objective
The goal of this project is to build a complete end-to-end retail sales analytics solution using real-world transactional data. The project covers raw data cleaning, relational data warehousing, SQL reporting views, and an interactive three-page business intelligence dashboard to help decision-makers track revenue, profit margins, customer behavior, and product return trends.

---

## 2. Tools and Technologies Used
* **Data Cleaning & Preprocessing:** Python (`pandas`, `numpy`) in Visual Studio Code
* **Data Warehousing & SQL Views:** Oracle Database 21c Express Edition (`RETAIL_DW`)
* **Data Modeling & Visualization:** Power BI Desktop (Star Schema & Custom DAX Measures)

---

## 3. End-to-End Workflow
1. **Data Cleaning (Python):** Started with a raw CSV dataset (`retail_sales_dataset.csv`) containing 4,310 records. Removed duplicate and invalid entries, standardized date formats, handled missing values, and exported 4,067 clean order records.
2. **Data Warehouse Modeling (Oracle 21c XE):** Designed a 5-table Star Schema inside the `RETAIL_DW` schema with one central fact table and four dimension tables (Date, Customer, Product, and Store/Region). Created consolidated SQL reporting views (`VW_SALES_MASTER`) to simplify reporting queries.
3. **Business Intelligence Dashboard (Power BI):** Connected Power BI Desktop to the Oracle reporting views, configured custom chronological month sorting (`MONTH_NAME` sorted by `MONTH_NUM`), created 7 custom DAX measures (`Total Revenue`, `Total Profit`, `Profit Margin %`, `Total Orders`, `Avg Order Value`, `Return Rate %`, and `Avg CSAT`), and built three interactive report pages.

---

## 4. Dashboard Overview & Key Findings

![Executive Overview](powerbi/screenshots/01_executive_overview.png)
![Regional & Customer](powerbi/screenshots/02_regional_customer.png)
![Operations & Product](powerbi/screenshots/03_operations_product.png)

### Page 1: Executive Overview
* **Overall Performance:** Across 4,067 valid orders, the business generated **₹26.26 Crore (262.63M)** in total revenue and **₹4.92 Crore (49.17M)** in total profit, achieving an overall **Profit Margin of 18.72%** and an **Average Order Value of ₹64.57K**.
* **Seasonal Trends:** Sales peak in **January (~₹3.19 Cr)**, **August (~₹2.76 Cr)**, and **September (~₹2.72 Cr)**, while **February** and **December** record the lowest monthly sales (~₹1.48 Cr–₹1.50 Cr).
* **Regional Contribution:** The **South region** leads revenue generation with **₹7.33 Crore (27.89%)**, followed by **North (20.26%)**, **East (18.31%)**, **West (18.13%)**, and **Central (15.40%)**.

### Page 2: Regional & Customer Insights
* **Top Performing Cities:** **Kochi**, **Amritsar**, and **Chennai** generate the highest city-level revenue among all 20 tracked cities.
* **Customer Demographics:** Customers aged **26–35** and **36–45** contribute the largest share of both revenue and profit, making them the core target segments.
* **Payment Preferences:** Digital payments dominate order volume, led by **UPI (17.85%)** and **Credit Card (17.24%)**, followed closely by **Cash on Delivery (16.57%)**, **EMI (16.30%)**, **Debit Card (16.23%)**, and **Net Banking (15.81%)**.

### Page 3: Product & Operations Deep Dive
* **Operational Metrics:** Out of all orders, **65.06%** are delivered, **14.51%** are returned, and **8.21%** are cancelled. The average shipping time is **5.64 days**, and the average customer satisfaction score (**Avg CSAT**) is **3.02 out of 5**.
* **Revenue vs. Margin Trade-off:** **Electronics** drives the highest top-line revenue—led by **Tablet (₹3.58 Cr)**, **Laptop (₹2.67 Cr)**, and **Headphones (₹2.55 Cr)**—but operates at lower profit margins (**11.7%–13.2%**) and suffers the highest return rate (**over 16%**).
* **High-Margin Categories:** **Clothing** and **Books** generate smaller revenue volumes but deliver much stronger profit margins, led by **Jacket (38.22%)**, **Self-Help Book (36.65%)**, **Saree (35.69%)**, **Dress (35.62%)**, and **Jeans (35.52%)**, while maintaining lower return rates (~13%–13.8%).

---

## 5. Business Recommendations
* **Reduce Electronics Returns:** Improve product descriptions, packaging quality, and pre-dispatch quality checks for high-value electronics like tablets and laptops to bring down the 16%+ return rate.
* **Promote High-Margin Categories:** Run targeted bundle offers and seasonal promotions for Clothing and Books to boost overall company profit margins above 20%.
* **Focus Campaigns on Core Segments:** Prioritize UPI cashback offers and loyalty campaigns for customers in the **26–45 age group** across top-performing cities like Kochi, Amritsar, and Chennai.