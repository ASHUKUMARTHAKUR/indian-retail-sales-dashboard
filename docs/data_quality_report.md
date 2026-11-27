# Data Quality & Reconciliation Report

## Overview
Before loading the Indian retail sales dataset into this Oracle Database, the raw CSV file (containing  `4,310` records) was checked and cleaned using Python (`python/02_clean_and_transform.py`). Corrupted records were separated into `data/rejected/rejected_records.csv` so that no valid sales numbers are distorted.

## Row & Revenue Reconciliation

| Stage | Row Count | Change | Total Sales Amount |
| :--- | :---: | :---: | :---: |
| **Raw Dataset (`retail_sales_dataset.csv`)** | 4,310 | — | 266,894,969.01 |
| **After Removing Blank Rows** | 4,280 | -30 blank rows | — |
| **After Removing Duplicate Orders** | 4,200 | -80 duplicate `order_id`s | — |
| **Quarantined Invalid Rows (`rejected_records.csv`)** | 133 | Sent to rejected file | — |
| **Final Clean Dataset (`retail_sales_cleaned.csv`)** | **4,067** | **Valid records ready for SQL** | **262,626,147.95** |

## Summary of Cleaning Rules Applied
1. **Blank & Duplicate Removal:** Dropped 30 completely empty rows and removed 80 duplicate entries based on `order_id` (keeping the first record).
2. **Quarantine Rules (133 Rows Rejected):** Moved rows with unparseable `order_date`, missing/zero/negative `quantity`, non-positive `sales_amount`, or negative `shipping_cost` and `days_to_ship` into `rejected_records.csv`.
3. **Text & Category Standardization:** Trimmed extra spaces from text fields, mapped 11 messy `gender` entries into `Male`, `Female`, and `Other`, and formatted `order_status` in title case.
4. **Outliers & Missing Values:** Replaced unrealistic `age` values (`< 10` or `> 100`) with null (`NA`) and filled missing `discount_pct` values with `0.0`.