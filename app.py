import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="CivicPulse Service Analytics",
    page_icon="📊",
    layout="wide"
)

DB_PATH = Path(__file__).parent / "public_dashboard.duckdb"

st.title("CivicPulse")
st.subheader("Service Analytics Dashboard")
st.caption(
    "Aravali Estates Facility Services | "
    "November 2025 – October 2026"
)

if not DB_PATH.exists():
<<<<<<< HEAD
    st.error("Public dashboard database not found.")
=======
    st.error("Database not found. Keep public_dashboard.duckdb beside app.py.")
>>>>>>> b999564b35483ff7aacdf1c266cd25153abb6505
    st.stop()


@st.cache_data
def load_data():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    requests = con.execute(
        "SELECT * FROM request_summary"
    ).df()

    compliance = con.execute(
        "SELECT * FROM compliance_summary"
    ).df()

    holds = con.execute(
        "SELECT * FROM holds_summary"
    ).df()

    penalties = con.execute(
        "SELECT * FROM penalty_summary"
    ).df()

    con.close()
    return requests, compliance, holds, penalties


try:
    requests, compliance, holds, penalties = load_data()
except Exception as e:
    st.error(f"Could not load dashboard data: {e}")
    st.stop()

if requests.empty:
    st.warning("No request records found.")
    st.stop()

requests["month"] = pd.to_datetime(requests["month"])

st.sidebar.header("Dashboard Filters")

sites = sorted(requests["site_name"].unique())
selected_sites = st.sidebar.multiselect(
    "Select sites", sites, default=sites
)

priorities = sorted(requests["priority_name"].unique())
selected_priorities = st.sidebar.multiselect(
    "Select priorities", priorities, default=priorities
)

filtered = requests[
    requests["site_name"].isin(selected_sites)
    & requests["priority_name"].isin(selected_priorities)
].copy()

total = int(filtered["total_requests"].sum())
completed = int(filtered["completed_requests"].sum())
open_requests = int(filtered["open_requests"].sum())
completion_rate = completed / total * 100 if total else 0

a, b, c, d = st.columns(4)
a.metric("Total Requests", f"{total:,}")
b.metric("Completed Requests", f"{completed:,}")
c.metric("Open Requests", f"{open_requests:,}")
d.metric("Completion Rate", f"{completion_rate:.1f}%")

st.divider()

st.subheader("Monthly Request Trend")

monthly = (
    filtered.groupby("month", as_index=False)["total_requests"]
    .sum()
    .sort_values("month")
)

if not monthly.empty:
    monthly["month_label"] = monthly["month"].dt.strftime("%b %Y")
    fig = px.line(
        monthly,
        x="month_label",
        y="total_requests",
        markers=True,
        title="Requests Raised by Month",
        labels={
            "month_label": "Month",
            "total_requests": "Requests"
        }
    )
    st.plotly_chart(fig, width="stretch")

left, right = st.columns(2)

with left:
    st.subheader("Requests by Site")
    site_data = (
        filtered.groupby("site_name", as_index=False)["total_requests"]
        .sum()
        .sort_values("total_requests", ascending=False)
    )
    st.plotly_chart(
        px.bar(site_data, x="site_name", y="total_requests"),
        width="stretch"
    )

with right:
    st.subheader("Priority Distribution")
    priority_data = (
        filtered.groupby("priority_name", as_index=False)["total_requests"]
        .sum()
    )
    st.plotly_chart(
        px.pie(
            priority_data,
            names="priority_name",
            values="total_requests",
            hole=0.4
        ),
        width="stretch"
    )

st.divider()

st.subheader("Contract Compliance")
if not compliance.empty:
    st.dataframe(compliance, width="stretch")
else:
    st.info("No compliance records available.")

st.subheader("On-Hold Requests")
if not holds.empty:
    st.dataframe(holds, width="stretch")
else:
    st.info("No hold records available.")

st.subheader("Penalty Exposure Status")
st.warning(
    "Penalty amounts are not presented as final. "
    "Contract confirmation is pending."
)
if not penalties.empty:
    st.dataframe(penalties, width="stretch")
else:
    st.info("No penalty records available.")

st.subheader("Site Performance Summary")
summary = (
    filtered.groupby("site_name", as_index=False)
    .agg(
        Total_Requests=("total_requests", "sum"),
        Completed=("completed_requests", "sum"),
        Open=("open_requests", "sum")
    )
)
st.dataframe(summary, width="stretch")

st.caption(
<<<<<<< HEAD
    "CivicPulse Phase 1 | "
    "Data source: Aggregated privacy-screened dashboard database"
=======
    "CivicPulse Phase 1 | Data source: Validated DuckDB warehouse"
>>>>>>> b999564b35483ff7aacdf1c266cd25153abb6505
)
