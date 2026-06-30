"""
Superstore Performance Dashboard
The 2026 Data Insights & Storytelling Challenge — ISYS6915003 Data Visualization
Run locally with:  streamlit run app.py
Deploy free at:     https://share.streamlit.io
"""
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Superstore Performance Dashboard", layout="wide", page_icon="📊")

PALETTE = {"Furniture": "#1B5E6F", "Office Supplies": "#E07A3E", "Technology": "#3FA796"}

# ---------------------------------------------------------------- data ----
@st.cache_data
def load_data():
    df = pd.read_csv("superstore_cleaned.csv", parse_dates=["Order Date", "Ship Date"])
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)
    return df

df = load_data()

# -------------------------------------------------------------- styling ---
st.markdown("""
<style>
    .block-container {padding-top: 1.5rem;}
    div[data-testid="stMetricValue"] {font-size: 1.6rem; font-weight: 700;}
</style>
""", unsafe_allow_html=True)

st.markdown("###### BUSINESS ANALYTICS · RETAIL SALES FUNNEL")
st.title("Superstore Performance Dashboard")
st.caption(
    "Sales, profit and discount behavior across 9,994 U.S. orders, 2014–2017. "
    "Use the filters in the sidebar to drill into a region, category or date range."
)

# --------------------------------------------------------------- filters --
st.sidebar.header("Filters")
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
min_d, max_d = df["Order Date"].min().date(), df["Order Date"].max().date()
date_range = st.sidebar.date_input("Order Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)

if st.sidebar.button("Reset filters"):
    st.rerun()

if len(date_range) == 2:
    start_d, end_d = date_range
else:
    start_d, end_d = min_d, max_d

mask = (
    df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & (df["Order Date"].dt.date >= start_d)
    & (df["Order Date"].dt.date <= end_d)
)
fdf = df[mask]

if fdf.empty:
    st.warning("No orders match the current filters. Try widening your selection.")
    st.stop()

# ------------------------------------------------------------------ KPIs --
total_sales = fdf["Sales"].sum()
total_profit = fdf["Profit"].sum()
avg_discount = fdf["Discount"].mean()
loss_pct = (fdf["Profit"] < 0).mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"${total_sales:,.0f}", f"{len(fdf):,} orders")
c2.metric("Total Profit", f"${total_profit:,.0f}", f"{100*total_profit/total_sales:.1f}% margin")
c3.metric("Avg. Discount", f"{avg_discount*100:.1f}%")
c4.metric("Loss-Making Orders", f"{loss_pct*100:.1f}%")

st.divider()

# ------------------------------------------------------------- chart row 1
left, right = st.columns([1.3, 1])

with left:
    st.subheader("Monthly Sales & Profit Trend")
    monthly = fdf.groupby("Order Month").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["Order Month"], y=monthly["Sales"], name="Total Sales",
                          marker_color="#1B5E6F66"), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["Order Month"], y=monthly["Profit"], name="Total Profit",
                              line=dict(color="#E07A3E", width=3)), secondary_y=True)
    fig.update_layout(height=380, margin=dict(t=10, l=10, r=10, b=10),
                       plot_bgcolor="#FBF8F2", paper_bgcolor="#FBF8F2",
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
    fig.update_yaxes(title_text="Sales", secondary_y=False)
    fig.update_yaxes(title_text="Profit", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Sales by Sub-Category")
    sub = fdf.groupby("Sub-Category")["Sales"].sum().sort_values().reset_index()
    fig2 = px.bar(sub, x="Sales", y="Sub-Category", orientation="h", color_discrete_sequence=["#1B5E6F"])
    fig2.update_layout(height=380, margin=dict(t=10, l=10, r=10, b=10),
                        plot_bgcolor="#FBF8F2", paper_bgcolor="#FBF8F2", showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

# ------------------------------------------------------------- chart row 2
left2, right2 = st.columns([1, 1.3])

with left2:
    st.subheader("Discount vs. Profit Margin")
    bucket = fdf.groupby(["Category", "Order Month"]).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum"), Discount=("Discount", "mean")
    ).reset_index()
    bucket["Margin %"] = 100 * bucket["Profit"] / bucket["Sales"]
    fig3 = px.scatter(bucket, x="Discount", y="Margin %", color="Category",
                       color_discrete_map=PALETTE, hover_data=["Order Month"])
    fig3.update_layout(height=380, margin=dict(t=10, l=10, r=10, b=10),
                        plot_bgcolor="#FBF8F2", paper_bgcolor="#FBF8F2",
                        legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig3, use_container_width=True)

with right2:
    st.subheader("Sales Intensity: Region × Month")
    heat = fdf.groupby(["Region", "Order Month"])["Sales"].sum().reset_index()
    pivot = heat.pivot(index="Region", columns="Order Month", values="Sales").fillna(0)
    fig4 = px.imshow(pivot, color_continuous_scale=[[0, "#FBF8F2"], [1, "#1B5E6F"]], aspect="auto",
                      labels=dict(color="Sales"))
    fig4.update_layout(height=380, margin=dict(t=10, l=10, r=10, b=10),
                        plot_bgcolor="#FBF8F2", paper_bgcolor="#FBF8F2")
    st.plotly_chart(fig4, use_container_width=True)

st.divider()
st.caption("Built for ISYS6915003 Data Visualization · The 2026 Data Insights & Storytelling Challenge "
           "· Source: Sample – Superstore dataset")
