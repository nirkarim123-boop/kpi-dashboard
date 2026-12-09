"""
Store KPI Dashboard (Streamlit)

Shows yesterday's business at a glance (revenue, orders, average order value),
daily revenue for the last 30 days and revenue by product category.
A single region selectbox filters everything on the page.

Run locally:  streamlit run app.py
"""

from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).parent / "orders.csv"

st.set_page_config(page_title="Store KPI Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_FILE, parse_dates=["order_date"])
    # The data is dummy data. Shift the dates so that the last day in the file
    # is always "yesterday" - this keeps the dashboard meaningful whenever it is opened.
    yesterday = pd.Timestamp(date.today() - timedelta(days=1))
    df["order_date"] = df["order_date"] + (yesterday - df["order_date"].max())
    return df


df_all = load_data()
yesterday = df_all["order_date"].max()

# ------------------------------------------------------------------ filter
st.sidebar.header("Filter")
regions = ["All regions"] + sorted(df_all["region"].unique())
region = st.sidebar.selectbox("Region", regions)

df = df_all if region == "All regions" else df_all[df_all["region"] == region]

st.sidebar.caption(f"{len(df_all):,} order lines in the dataset (dummy data).")

# ------------------------------------------------------------------ header
st.title("📊 Store KPI Dashboard")
st.caption(f"Yesterday: **{yesterday:%A, %d %B %Y}** · Region: **{region}**")


# ------------------------------------------------------------------ KPIs
def kpis(day: pd.Timestamp) -> tuple[float, int, float]:
    d = df[df["order_date"] == day]
    revenue = d["revenue"].sum()
    orders = d["order_id"].nunique()
    aov = revenue / orders if orders else 0.0
    return revenue, orders, aov


rev, orders, aov = kpis(yesterday)
rev_prev, orders_prev, aov_prev = kpis(yesterday - pd.Timedelta(days=1))

c1, c2, c3 = st.columns(3)
c1.metric("Total revenue", f"€{rev:,.2f}", f"{rev - rev_prev:+,.2f} € vs. day before")
c2.metric("Number of orders", f"{orders:,}", f"{orders - orders_prev:+d} vs. day before")
c3.metric("Average order value", f"€{aov:,.2f}", f"{aov - aov_prev:+,.2f} € vs. day before")

st.divider()

# ------------------------------------------------------------------ charts
left, right = st.columns(2)

with left:
    st.subheader("Daily revenue – last 30 days")
    start = yesterday - pd.Timedelta(days=29)
    last30 = df[df["order_date"].between(start, yesterday)]
    daily = (last30.groupby("order_date")["revenue"].sum()
                   .reindex(pd.date_range(start, yesterday), fill_value=0))
    daily.index.name = "Date"
    st.line_chart(daily.rename("Revenue (€)"))

with right:
    st.subheader("Revenue by product category – last 30 days")
    by_cat = last30.groupby("category", as_index=False)["revenue"].sum()
    # Altair chart so that the y-axis always starts at 0 (otherwise small bars disappear)
    bar = alt.Chart(by_cat).mark_bar().encode(
        x=alt.X("category:N", sort="-y", title="Category"),
        y=alt.Y("revenue:Q", title="Revenue (€)", scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("category:N", title="Category"),
                 alt.Tooltip("revenue:Q", title="Revenue (€)", format=",.2f")],
    )
    st.altair_chart(bar, use_container_width=True)

with st.expander("Show yesterday's orders"):
    st.dataframe(df[df["order_date"] == yesterday].drop(columns="order_date"),
                 hide_index=True, use_container_width=True)
