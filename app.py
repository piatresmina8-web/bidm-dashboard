"""Superstore Executive BI Dashboard (BIDM - Assignment 3).

Run locally:  streamlit run app.py
Data:         data/Sample - Superstore.csv  (Kaggle: vivek468/superstore-dataset-final)
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="Superstore Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_DIR = Path(__file__).parent / "data"   # relative path, no hardcoded local paths
DEFAULT_FILE = DATA_DIR / "Sample - Superstore.csv"
TARGET_MARGIN = 12.0                         # business target for profit margin (%)
GREEN, RED, BLUE = "#10b981", "#f43f5e", "#3b82f6"


# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    path = DEFAULT_FILE
    if not path.exists():
        csvs = sorted(DATA_DIR.glob("*.csv"))
        if not csvs:
            return pd.DataFrame()
        path = csvs[0]

    df = pd.read_csv(path, encoding="latin1")
    df = df.drop_duplicates()

    dates = pd.to_datetime(df["Order Date"], format="%m/%d/%Y", errors="coerce")
    if dates.isna().mean() > 0.5:  # fallback for a different date format
        dates = pd.to_datetime(df["Order Date"], dayfirst=True, errors="coerce")
    df["Order Date"] = dates
    df = df.dropna(subset=["Order Date", "Sales", "Profit"])
    df["Year"] = df["Order Date"].dt.year
    return df


def fmt_money(x: float) -> str:
    if abs(x) >= 1e6:
        return f"${x / 1e6:,.2f}M"
    if abs(x) >= 1e3:
        return f"${x / 1e3:,.1f}K"
    return f"${x:,.0f}"


def compute_kpis(d: pd.DataFrame) -> dict:
    sales, profit = d["Sales"].sum(), d["Profit"].sum()
    return {
        "sales": sales,
        "profit": profit,
        "margin": profit / sales * 100 if sales else 0.0,
        "orders": d["Order ID"].nunique(),
        "discount": d["Discount"].mean() * 100 if len(d) else 0.0,
    }


def pct_change(cur: float, prev: float):
    return (cur - prev) / abs(prev) * 100 if prev else None


def build_insights(f: pd.DataFrame) -> list[str]:
    """Automated insight callouts computed from the *filtered* data."""
    out = []

    reg = f.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    out.append(
        f"🏆 **{reg.index[0]}** is the top region by sales "
        f"({fmt_money(reg.iloc[0])}, {reg.iloc[0] / reg.sum() * 100:.0f}% of the selection)."
    )

    sub = f.groupby("Sub-Category")["Profit"].sum().sort_values()
    out.append(
        f"💰 Most profitable sub-category: **{sub.index[-1]}** ({fmt_money(sub.iloc[-1])}). "
        f"Weakest: **{sub.index[0]}** ({fmt_money(sub.iloc[0])})."
    )

    losers = int((sub < 0).sum())
    if losers:
        out.append(f"⚠️ **{losers}** sub-categor{'y is' if losers == 1 else 'ies are'} loss-making in this selection.")

    heavy, light = f[f["Discount"] >= 0.30], f[f["Discount"] < 0.30]
    if len(heavy) and len(light) and heavy["Sales"].sum() and light["Sales"].sum():
        m_h = heavy["Profit"].sum() / heavy["Sales"].sum() * 100
        m_l = light["Profit"].sum() / light["Sales"].sum() * 100
        out.append(
            f"🏷️ Orders discounted **30%+** have a margin of **{m_h:.1f}%** "
            f"vs **{m_l:.1f}%** for lighter discounts."
        )
    return out


# ----------------------------------------------------------------------------
# Load + sidebar filters
# ----------------------------------------------------------------------------
df = load_data()

st.title("📊 Superstore Executive BI Dashboard")
st.caption("Interactive sales & profitability analysis · Streamlit + Plotly")

if df.empty:
    st.error("No dataset found. Put the Superstore CSV inside the `data/` folder (see README).")
    st.stop()

st.sidebar.header("🎛️ Filters")
all_years = sorted(df["Year"].unique())
years = st.sidebar.multiselect("Year", all_years, default=all_years)
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
segments = st.sidebar.multiselect("Customer Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))

# Empty-state handling
if not (years and regions and categories and segments):
    st.warning("⚠️ Please select at least one value in **every** filter to see the dashboard.")
    st.stop()

# `base` ignores the Year filter so we can compute year-over-year deltas
base = df[df["Region"].isin(regions) & df["Category"].isin(categories) & df["Segment"].isin(segments)]
f = base[base["Year"].isin(years)]

if f.empty:
    st.warning("No records match the current filters. Try widening your selection.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI cards
# ----------------------------------------------------------------------------
latest = max(years)
cur, prev = compute_kpis(base[base["Year"] == latest]), compute_kpis(base[base["Year"] == latest - 1])
has_prev = (base["Year"] == latest - 1).any()
k = compute_kpis(f)
yoy_help = f"Delta = {latest} vs {latest - 1} (same filters)."


def yoy(key):
    if not has_prev:
        return None
    v = pct_change(cur[key], prev[key])
    return None if v is None else f"{v:+.1f}% YoY"


c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", fmt_money(k["sales"]), yoy("sales"), help=yoy_help)
c2.metric("Total Profit", fmt_money(k["profit"]), yoy("profit"), help=yoy_help)
c3.metric(
    "Profit Margin",
    f"{k['margin']:.1f}%",
    f"{k['margin'] - TARGET_MARGIN:+.1f} pts vs {TARGET_MARGIN:.0f}% target",
)
c4.metric("Orders", f"{k['orders']:,}", yoy("orders"), help=yoy_help)
overall_disc = df["Discount"].mean() * 100
c5.metric(
    "Avg Discount",
    f"{k['discount']:.1f}%",
    f"{k['discount'] - overall_disc:+.1f} pts vs overall",
    delta_color="inverse",  # lower discount = good
)

# ----------------------------------------------------------------------------
# Automated insights
# ----------------------------------------------------------------------------
st.subheader("💡 Automated Insights")
st.info("\n\n".join(build_insights(f)).replace("$", r"\$"))
st.divider()

# ----------------------------------------------------------------------------
# Visual 1 — Trend (dual axis)
# ----------------------------------------------------------------------------
st.subheader("📈 Monthly Sales & Profit Trend")
monthly = f.groupby(pd.Grouper(key="Order Date", freq="MS"))[["Sales", "Profit"]].sum().reset_index()
fig1 = make_subplots(specs=[[{"secondary_y": True}]])
fig1.add_bar(x=monthly["Order Date"], y=monthly["Sales"], name="Sales", marker_color=BLUE, opacity=0.75)
fig1.add_trace(
    go.Scatter(x=monthly["Order Date"], y=monthly["Profit"], name="Profit", mode="lines+markers", line=dict(color=GREEN, width=3)),
    secondary_y=True,
)
fig1.update_yaxes(title_text="Sales ($)", secondary_y=False)
fig1.update_yaxes(title_text="Profit ($)", secondary_y=True)
fig1.update_layout(hovermode="x unified", legend=dict(orientation="h", y=1.1), margin=dict(t=30, b=10))
st.plotly_chart(fig1, width="stretch")

# ----------------------------------------------------------------------------
# Visuals 2 & 3 — Comparison + Relationship
# ----------------------------------------------------------------------------
left, right = st.columns(2)

with left:
    st.subheader("📊 Profit Comparison")
    dim = st.selectbox("Compare by", ["Region", "Category", "Sub-Category", "Segment", "Ship Mode"], index=2)
    g = f.groupby(dim).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index().sort_values("Profit")
    g["Result"] = np.where(g["Profit"] >= 0, "Profit", "Loss")
    fig2 = px.bar(
        g, x="Profit", y=dim, orientation="h", color="Result",
        color_discrete_map={"Profit": GREEN, "Loss": RED}, hover_data={"Sales": ":,.0f", "Profit": ":,.0f"},
    )
    fig2.update_layout(showlegend=False, margin=dict(t=10, b=10))
    st.plotly_chart(fig2, width="stretch")

sub = (
    f.groupby(["Category", "Sub-Category"])
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Discount=("Discount", "mean"))
    .reset_index()
)
sub["Margin %"] = sub["Profit"] / sub["Sales"] * 100
sub["Avg Discount %"] = sub["Discount"] * 100

with right:
    st.subheader("🔗 Discount vs Profit Margin")
    fig3 = px.scatter(
        sub, x="Avg Discount %", y="Margin %", size="Sales", color="Category", hover_name="Sub-Category",
        trendline="ols" if len(sub) >= 3 else None, trendline_scope="overall",
    )
    fig3.add_hline(y=0, line_dash="dot", line_color="gray")
    fig3.update_layout(margin=dict(t=10, b=10))
    st.plotly_chart(fig3, width="stretch")

# ----------------------------------------------------------------------------
# Visual 4 — Drilldown treemap
# ----------------------------------------------------------------------------
st.subheader("🧭 Drilldown: Category → Sub-Category (size = Sales, color = Margin %)")
fig4 = px.treemap(
    sub, path=["Category", "Sub-Category"], values="Sales", color="Margin %",
    color_continuous_scale="RdYlGn", color_continuous_midpoint=0,
)
fig4.update_layout(margin=dict(t=10, b=10))
st.plotly_chart(fig4, width="stretch")

# ----------------------------------------------------------------------------
# Data export
# ----------------------------------------------------------------------------
st.divider()
with st.expander("🗂️ Preview filtered data"):
    st.dataframe(f.head(200), width="stretch")

st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=f.to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered.csv",
    mime="text/csv",
)
st.caption(f"Showing {len(f):,} of {len(df):,} rows.")
