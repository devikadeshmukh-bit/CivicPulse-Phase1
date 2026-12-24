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
st.caption("Aravali Estates Facility Services | November 2025 – October 2026")

if not DB_PATH.exists():
    st.error("Database not found. Keep public_dashboard.duckdb beside app.py.")
    st.stop()

@st.cache_data
def load_data():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    requests = con.execute("""
        SELECT
            f.req_no,
            f.raised_at,
            f.completed_at,
            f.status,
            COALESCE(s.site_name, 'Unallocated') AS site_name,
            COALESCE(c.category_name, 'Unclassified') AS category_name,
            COALESCE(p.priority_name, 'Unassigned') AS priority_name
        FROM fact_requests f
        LEFT JOIN dim_site s ON f.site_id = s.site_id
        LEFT JOIN dim_category c ON f.category_id = c.category_id
        LEFT JOIN dim_priority p ON f.priority_id = p.priority_id
    """).df()

    compliance = con.execute("""
        SELECT compliance_status, COUNT(*) AS requests
        FROM r13_compliance_staging
        GROUP BY compliance_status
    """).df()

    holds = con.execute("""
        SELECT hold_reporting_category, COUNT(*) AS requests
        FROM r14_on_hold_staging
        GROUP BY hold_reporting_category
    """).df()

    penalties = con.execute("""
        SELECT snapshot_status, calculation_status, COUNT(*) AS records
        FROM r20_penalty_exposure_staging
        GROUP BY snapshot_status, calculation_status
    """).df()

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

requests["raised_at"] = pd.to_datetime(requests["raised_at"])
requests["completed_at"] = pd.to_datetime(requests["completed_at"])

# Sidebar filters
st.sidebar.header("Dashboard Filters")

sites = sorted(requests["site_name"].dropna().unique())
selected_sites = st.sidebar.multiselect(
    "Select sites",
    sites,
    default=sites
)

priorities = sorted(requests["priority_name"].dropna().unique())
selected_priorities = st.sidebar.multiselect(
    "Select priorities",
    priorities,
    default=priorities
)

filtered = requests[
    requests["site_name"].isin(selected_sites)
    & requests["priority_name"].isin(selected_priorities)
].copy()

# KPI cards
total = filtered["req_no"].nunique()
completed = filtered["completed_at"].notna().sum()
open_requests = total - completed
completion_rate = (completed / total * 100) if total else 0

a, b, c, d = st.columns(4)
a.metric("Total Requests", f"{total:,}")
b.metric("Completed Requests", f"{completed:,}")
c.metric("Open Requests", f"{open_requests:,}")
d.metric("Completion Rate", f"{completion_rate:.1f}%")

st.divider()

# Monthly trend
st.subheader("Monthly Request Trend")

monthly = (
    filtered.dropna(subset=["raised_at"])
    .assign(month=lambda x: x["raised_at"].dt.to_period("M").astype(str))
    .groupby("month")
    .agg(Requests=("req_no", "nunique"))
    .reset_index()
)

if not monthly.empty:
    fig = px.line(
        monthly,
        x="month",
        y="Requests",
        markers=True,
        title="Requests Raised by Month"
    )
    st.plotly_chart(fig, use_container_width=True)

# Site and priority charts
left, right = st.columns(2)

with left:
    st.subheader("Requests by Site")
    site_data = (
        filtered.groupby("site_name")["req_no"]
        .nunique()
        .reset_index(name="Requests")
        .sort_values("Requests", ascending=False)
    )
    st.plotly_chart(
        px.bar(site_data, x="site_name", y="Requests"),
        use_container_width=True
    )

with right:
    st.subheader("Priority Distribution")
    priority_data = (
        filtered.groupby("priority_name")["req_no"]
        .nunique()
        .reset_index(name="Requests")
    )
    st.plotly_chart(
        px.pie(
            priority_data,
            names="priority_name",
            values="Requests",
            hole=0.4
        ),
        use_container_width=True
    )

st.divider()

# Compliance
st.subheader("Contract Compliance")

if not compliance.empty:
    st.dataframe(compliance, use_container_width=True)
else:
    st.info("No compliance records available.")

# Holds
st.subheader("On-Hold Requests")

if not holds.empty:
    st.dataframe(holds, use_container_width=True)
else:
    st.info("No hold records available.")

# Penalty status
st.subheader("Penalty Exposure Status")

st.warning(
    "Penalty amounts are not presented as final. "
    "Contract confirmation is pending."
)

if not penalties.empty:
    st.dataframe(penalties, use_container_width=True)
else:
    st.info("No penalty exposure records available.")

# Site summary
st.subheader("Site Performance Summary")

summary = (
    filtered.groupby("site_name")
    .agg(
        Total_Requests=("req_no", "nunique"),
        Completed=("completed_at", lambda x: x.notna().sum()),
        Open=("completed_at", lambda x: x.isna().sum())
    )
    .reset_index()
)

st.dataframe(summary, use_container_width=True)

st.caption(
    "CivicPulse Phase 1 | Data source: Validated DuckDB warehouse"
)
