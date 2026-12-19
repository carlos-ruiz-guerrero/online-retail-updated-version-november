from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from online_retail.data import load_clean_transactions


st.set_page_config(
    page_title="Online Retail Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    processed = ROOT / "data" / "processed" / "online_retail_clean.csv"
    legacy = ROOT / "online_retail_clean.csv"
    path = processed if processed.exists() else legacy
    if not path.exists():
        raise FileNotFoundError(
            "Clean transaction data is missing. Run "
            "`python scripts/run_pipeline.py`."
        )
    return load_clean_transactions(path)


df = load_data()

st.title("🛍️ Online Retail Customer Segmentation Dashboard")
st.markdown(
    "Sales performance, customer value, RFM segmentation, "
    "and Pareto analysis for the UCI Online Retail Dataset."
)

st.sidebar.header("Filters")
countries = st.sidebar.multiselect(
    "Select Countries",
    options=sorted(df["Country"].dropna().unique()),
    default=sorted(df["Country"].dropna().unique()),
)
date_range = st.sidebar.date_input(
    "Date Range",
    value=(df["InvoiceDate"].min().date(), df["InvoiceDate"].max().date()),
)

filtered = df[df["Country"].isin(countries)].copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = map(pd.to_datetime, date_range)
else:
    start_date = end_date = pd.to_datetime(date_range)

filtered = filtered[
    (filtered["InvoiceDate"] >= start_date)
    & (filtered["InvoiceDate"] <= end_date)
]

if filtered.empty:
    st.warning("No data available for selected filters.")
    st.stop()

total_revenue = filtered["Revenue"].sum()
total_orders = filtered["InvoiceNo"].nunique()
total_customers = filtered["CustomerID"].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0

st.subheader("Executive Summary")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Revenue", f"£{total_revenue:,.0f}")
col2.metric("Orders", f"{total_orders:,}")
col3.metric("Customers", f"{total_customers:,}")
col4.metric("Avg Order Value", f"£{avg_order_value:,.2f}")

st.markdown("---")
st.subheader("📈 Monthly Revenue Trend")
monthly_revenue = (
    filtered.set_index("InvoiceDate")
    .resample("ME")["Revenue"]
    .sum()
    .reset_index()
)
st.plotly_chart(
    px.line(monthly_revenue, x="InvoiceDate", y="Revenue", markers=True),
    use_container_width=True,
)

st.markdown("---")
st.subheader("🌍 Revenue by Country")
country_sales = (
    filtered.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)
st.plotly_chart(
    px.bar(
        country_sales,
        x="Revenue",
        y="Country",
        orientation="h",
        color="Revenue",
    ),
    use_container_width=True,
)

st.markdown("---")
st.subheader("🏆 Top Products by Revenue")
top_products = (
    filtered.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(20)
    .reset_index()
)
st.plotly_chart(
    px.bar(top_products, x="Revenue", y="Description", orientation="h"),
    use_container_width=True,
)

st.markdown("---")
st.subheader("🤖 Customer Segmentation")
snapshot_date = filtered["InvoiceDate"].max()
rfm = (
    filtered.groupby("CustomerID")
    .agg(
        Recency=("InvoiceDate", lambda values: (snapshot_date - values.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("Revenue", "sum"),
    )
    .reset_index()
)
rfm["Monetary"] = rfm["Monetary"].round(2)

from online_retail.rfm import assign_segments

rfm = assign_segments(rfm)
segment_counts = rfm["Segment"].value_counts().reset_index()
segment_counts.columns = ["Segment", "Count"]
st.plotly_chart(
    px.pie(segment_counts, names="Segment", values="Count", hole=0.4),
    use_container_width=True,
)

st.markdown("---")
st.subheader("📊 Customer Value Matrix")
st.plotly_chart(
    px.scatter(
        rfm,
        x="Frequency",
        y="Monetary",
        color="Segment",
        size="Monetary",
        hover_data=["CustomerID", "Recency"],
    ),
    use_container_width=True,
)

st.markdown("---")
st.subheader("💰 Pareto Analysis")
customer_sales = (
    filtered.groupby("CustomerID")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)
cumulative = customer_sales.cumsum() / customer_sales.sum() * 100
customer_pct = np.arange(1, len(customer_sales) + 1) / len(customer_sales) * 100
pareto = pd.DataFrame(
    {"Customers (%)": customer_pct, "Revenue (%)": cumulative.values}
)
pareto_fig = px.line(pareto, x="Customers (%)", y="Revenue (%)")
pareto_fig.add_hline(y=80, line_dash="dash")
pareto_fig.add_vline(x=20, line_dash="dash")
st.plotly_chart(pareto_fig, use_container_width=True)

st.markdown("---")
st.subheader("📄 Dataset Preview")
st.dataframe(filtered.head(100), use_container_width=True)
st.download_button(
    "⬇️ Download Dataset",
    data=filtered.to_csv(index=False),
    file_name="online_retail_filtered.csv",
    mime="text/csv",
)
