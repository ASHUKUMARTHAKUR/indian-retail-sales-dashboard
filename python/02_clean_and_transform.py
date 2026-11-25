import pandas as pd

# Loading CSV file
data_sales = pd.read_csv("data/raw/retail_sales_dataset.csv")


rows_start  = len(data_sales)
sales_start = data_sales["sales_amount"].sum()

print("Starting rows:", rows_start)
print("Starting total sales:", round(sales_start, 2))


data_sales = data_sales.dropna(how="all").copy()

# Trimming Extra Spaces from string columns
for col in data_sales.select_dtypes(include="string").columns:
    data_sales[col] = data_sales[col].str.strip()

# Removing duplicates
data_sales = data_sales.drop_duplicates()
data_sales = data_sales.drop_duplicates(subset=["order_id"], keep="first")

print("Rows after removing blanks & duplicates:", len(data_sales))

# Converting order_date to datetime format
data_sales["order_date"] = pd.to_datetime(
    data_sales["order_date"], format="mixed", dayfirst=True, errors="coerce"
)

# Identify invalid rows based on the following criteria:
invalid_mask = (
    data_sales["order_date"].isna()
    | data_sales["quantity"].isna()
    | (data_sales["quantity"] <= 0)
    | (data_sales["sales_amount"] <= 0)
    | (data_sales["shipping_cost"] < 0)
    | (data_sales["days_to_ship"] < 0)
)

# Separate invalid rows into a new DataFrame and add a reject reason
rejected_data = data_sales[invalid_mask].copy()
rejected_data["reject_reason"] = "Invalid date or missing/negative numeric field"

data_sales = data_sales[~invalid_mask].copy()

print("Rejected rows quarantined:", len(rejected_data))
print("Valid rows remaining:", len(data_sales))

# Standardize gender values to "Male", "Female", or "Other"
gender_lookup = {
    "m": "Male",
    "male": "Male",
    "f": "Female",
    "female": "Female",
    "other": "Other",
}
data_sales["gender"] = data_sales["gender"].str.lower().map(gender_lookup).fillna("Other")
data_sales["order_status"] = data_sales["order_status"].str.title()
data_sales["return_flag"] = data_sales["return_flag"].astype(bool)

# Fix age values outside the range of 10 to 100
data_sales.loc[(data_sales["age"] < 10) | (data_sales["age"] > 100), "age"] = pd.NA
data_sales["discount_pct"] = data_sales["discount_pct"].fillna(0.0)

# Format order_date to YYYY-MM-DD before exporting
data_sales["order_date"] = data_sales["order_date"].dt.strftime("%Y-%m-%d")
data_sales.to_csv("data/cleaned/retail_sales_cleaned.csv", index=False)
rejected_data.to_csv("data/rejected/rejected_records.csv", index=False)

print("Final cleaned rows:", len(data_sales))
print("Final total sales:", round(data_sales["sales_amount"].sum(), 2))
print("Files exported successfully!")