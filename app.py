import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Indian Retail Sales Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("data/cleaned/retail_sales_cleaned.csv")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["year_num"] = df["order_date"].dt.year
    df["month_num"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%B")
    df["is_returned"] = df["return_flag"].astype(str).str.lower().isin(["true", "1", "yes"])

    if "age_group" not in df.columns and "age" in df.columns:
        bins = [0, 25, 35, 45, 60, 120]
        labels = ["18-25", "26-35", "36-45", "46-60", "60+"]
        df["age_group"] = pd.cut(df["age"], bins=bins, labels=labels).astype(str).replace("nan", "Unknown")
    return df

df = load_data()

# --- Sidebar Slicers ---
st.sidebar.header("Filter Dashboard")
years = sorted(df["year_num"].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("Year", years, default=years)

regions = sorted(df["region"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

categories = sorted(df["product_category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect("Product Category", categories, default=categories)

filtered_df = df[
    df["year_num"].isin(selected_years)
    & df["region"].isin(selected_regions)
    & df["product_category"].isin(selected_categories)
]

# --- Header ---
st.title("Indian Retail Sales Performance Dashboard")
st.caption("End-to-End Analytics Pipeline: Python → Oracle Data Warehouse → Interactive Dashboard | Ashu Kumar Thakur")

if filtered_df.empty:
    st.warning("No records match the selected filters. Please select at least one option in each slicer.")
    st.stop()

# --- Headline KPIs ---
total_rev = filtered_df["sales_amount"].sum()
total_profit = filtered_df["profit"].sum()
margin_pct = (total_profit / total_rev * 100) if total_rev > 0 else 0
total_orders = filtered_df["order_id"].nunique()
aov = (total_rev / total_orders) if total_orders > 0 else 0
return_rate = (filtered_df["is_returned"].mean() * 100) if len(filtered_df) > 0 else 0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Revenue", f"₹{total_rev/1e7:.2f} Cr")
c2.metric("Total Profit", f"₹{total_profit/1e7:.2f} Cr")
c3.metric("Profit Margin %", f"{margin_pct:.2f}%")
c4.metric("Total Orders", f"{total_orders:,}")
c5.metric("Avg Order Value", f"₹{aov/1e3:.2f}K")
c6.metric("Return Rate %", f"{return_rate:.2f}%")

st.divider()

# --- 3 Tabs (Matching Power BI Report Pages) ---
tab1, tab2, tab3 = st.tabs([
    "1. Executive Overview",
    "2. Regional & Customer Insights",
    "3. Product & Operations Deep Dive"
])

with tab1:
    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        monthly = (
            filtered_df.groupby(["month_num", "month_name"], as_index=False)
            .agg(Revenue=("sales_amount", "sum"), Profit=("profit", "sum"))
            .sort_values("month_num")
        )
        monthly_melted = monthly.melt(
            id_vars=["month_num", "month_name"],
            value_vars=["Revenue", "Profit"],
            var_name="Metric",
            value_name="Amount"
        )
        fig_month = px.bar(
            monthly_melted,
            x="month_name",
            y="Amount",
            color="Metric",
            barmode="group",
            title="Total Revenue & Profit by Month",
            color_discrete_map={"Revenue": "#1f77b4", "Profit": "#0b2e59"}
        )
        st.plotly_chart(fig_month, use_container_width=True)

    with col_right:
        reg_df = filtered_df.groupby("region", as_index=False)["sales_amount"].sum()
        fig_reg = px.pie(
            reg_df,
            names="region",
            values="sales_amount",
            hole=0.45,
            title="Total Revenue Share by Region"
        )
        st.plotly_chart(fig_reg, use_container_width=True)

    cat_df = (
        filtered_df.groupby("product_category", as_index=False)
        .agg(Revenue=("sales_amount", "sum"), Profit=("profit", "sum"))
        .sort_values("Revenue", ascending=True)
    )
    cat_melted = cat_df.melt(
        id_vars="product_category",
        value_vars=["Revenue", "Profit"],
        var_name="Metric",
        value_name="Amount"
    )
    fig_cat = px.bar(
        cat_melted,
        x="Amount",
        y="product_category",
        color="Metric",
        barmode="group",
        orientation="h",
        title="Total Revenue & Profit by Product Category",
        color_discrete_map={"Revenue": "#1f77b4", "Profit": "#0b2e59"}
    )
    st.plotly_chart(fig_cat, use_container_width=True)

with tab2:
    col1, col2, col3 = st.columns(3)

    with col1:
        city_df = (
            filtered_df.groupby("city", as_index=False)["sales_amount"]
            .sum()
            .sort_values("sales_amount", ascending=True)
            .tail(15)
        )
        fig_city = px.bar(
            city_df,
            x="sales_amount",
            y="city",
            orientation="h",
            title="Top 15 Cities by Revenue",
            color_discrete_sequence=["#1f77b4"]
        )
        st.plotly_chart(fig_city, use_container_width=True)

    with col2:
        age_df = (
            filtered_df.groupby("age_group", as_index=False)
            .agg(Revenue=("sales_amount", "sum"), Profit=("profit", "sum"))
            .sort_values("Revenue", ascending=False)
        )
        age_melted = age_df.melt(
            id_vars="age_group",
            value_vars=["Revenue", "Profit"],
            var_name="Metric",
            value_name="Amount"
        )
        fig_age = px.bar(
            age_melted,
            x="age_group",
            y="Amount",
            color="Metric",
            barmode="group",
            title="Revenue & Profit by Age Group",
            color_discrete_map={"Revenue": "#1f77b4", "Profit": "#0b2e59"}
        )
        st.plotly_chart(fig_age, use_container_width=True)

    with col3:
        pay_df = filtered_df["payment_method"].value_counts().reset_index()
        pay_df.columns = ["payment_method", "orders"]
        fig_pay = px.pie(
            pay_df,
            names="payment_method",
            values="orders",
            hole=0.45,
            title="Total Orders by Payment Method"
        )
        st.plotly_chart(fig_pay, use_container_width=True)

with tab3:
    op1, op2 = st.columns(2)
    op1.metric("Avg CSAT Score", f"{filtered_df['customer_satisfaction'].mean():.2f} / 5")
    op2.metric("Average Days To Ship", f"{filtered_df['days_to_ship'].mean():.2f} days")

    c_left, c_mid, c_right = st.columns([1, 1, 1.3])

    with c_left:
        status_df = filtered_df["order_status"].value_counts().reset_index()
        status_df.columns = ["order_status", "orders"]
        fig_status = px.pie(
            status_df,
            names="order_status",
            values="orders",
            hole=0.45,
            title="Orders by Status"
        )
        st.plotly_chart(fig_status, use_container_width=True)

    with c_mid:
        ret_df = (
            filtered_df.groupby("product_category", as_index=False)
            .agg(Return_Rate=("is_returned", lambda s: s.mean() * 100))
            .sort_values("Return_Rate", ascending=True)
        )
        fig_ret = px.bar(
            ret_df,
            x="Return_Rate",
            y="product_category",
            orientation="h",
            title="Return Rate % by Category",
            color_discrete_sequence=["#d62728"]
        )
        st.plotly_chart(fig_ret, use_container_width=True)

    with c_right:
        st.subheader("Product Performance Summary")
        prod_summary = (
            filtered_df.groupby("product_name", as_index=False)
            .agg(
                Total_Orders=("order_id", "nunique"),
                Total_Revenue=("sales_amount", "sum"),
                Total_Profit=("profit", "sum")
            )
            .sort_values("Total_Revenue", ascending=False)
        )
        prod_summary["Profit_Margin_%"] = (
            prod_summary["Total_Profit"] / prod_summary["Total_Revenue"] * 100
        ).round(2)
        st.dataframe(
            prod_summary[["product_name", "Total_Orders", "Total_Revenue", "Profit_Margin_%"]],
            use_container_width=True,
            hide_index=True
        )
