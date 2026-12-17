from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from core import REQUIRED_COLUMNS, build_business_summary, load_csv, make_download_csv, validate_data

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_FILE = BASE_DIR / "data" / "sample_orders.csv"

st.set_page_config(page_title="OpsCheck | Data Quality Dashboard", page_icon="📊", layout="wide")
st.title("OpsCheck — Operations Data Quality Dashboard")
st.caption("Validate imported records, review business metrics, and export clean data plus an issue log.")

with st.sidebar:
    st.header("Choose data")
    uploaded_file = st.file_uploader("Upload an orders CSV", type=["csv"])
    st.caption("No personal or contact information is required. You can use the included sample file.")
    st.divider()
    st.markdown("**Expected columns**")
    st.code(", ".join(REQUIRED_COLUMNS), language="text")

try:
    if uploaded_file is not None:
        source_data = load_csv(uploaded_file)
        source_label = uploaded_file.name
    else:
        source_data = load_csv(SAMPLE_FILE)
        source_label = "Included sample_orders.csv"
except Exception as exc:
    st.error(f"Could not read the selected file: {exc}")
    st.stop()

result = validate_data(source_data)
clean = result.clean_data
flagged = result.flagged_data
summary = build_business_summary(clean)

st.info(f"Data source: **{source_label}** · {len(source_data):,} records checked")

# Top-level operational metrics.
col1, col2, col3, col4 = st.columns(4)
col1.metric("Records checked", f"{len(source_data):,}")
col2.metric("Accepted records", f"{len(clean):,}")
col3.metric("Flagged records", f"{len(flagged):,}", delta=f"{len(flagged)} need review", delta_color="inverse")
col4.metric("Data quality rate", f"{(len(clean) / len(source_data) * 100 if len(source_data) else 0):.1f}%")

st.subheader("Business performance — accepted records only")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Paid revenue", f"₹{summary['paid_revenue']:,.2f}")
k2.metric("Paid orders", f"{summary['paid_orders']:,}")
k3.metric("Pending orders", f"{summary['pending_orders']:,}")
k4.metric("Average paid order", f"₹{summary['average_paid_order_value']:,.2f}")
st.caption("Business metrics exclude rows that failed validation, so incorrect records do not distort the report.")

left, right = st.columns(2)
with left:
    st.subheader("Revenue by region")
    if not clean.empty:
        region_revenue = clean[clean["payment_status"].eq("Paid")].groupby("region", as_index=False)["total_amount"].sum()
        if not region_revenue.empty:
            fig = px.bar(region_revenue, x="region", y="total_amount", labels={"region": "Region", "total_amount": "Paid revenue (₹)"})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No paid orders in accepted records.")
    else:
        st.info("No accepted records to chart.")
with right:
    st.subheader("Payment status")
    if not clean.empty:
        payment_counts = clean["payment_status"].value_counts().rename_axis("status").reset_index(name="orders")
        fig = px.pie(payment_counts, names="status", values="orders", hole=0.45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No accepted records to chart.")

st.subheader("Data quality review")
if result.issue_summary.empty:
    st.success("All records passed the validation checks.")
else:
    issue_left, issue_right = st.columns([1, 1.4])
    with issue_left:
        st.dataframe(result.issue_summary, hide_index=True, use_container_width=True)
    with issue_right:
        issue_fig = px.bar(result.issue_summary, x="records_affected", y="issue_type", orientation="h", labels={"records_affected": "Records affected", "issue_type": "Issue"})
        issue_fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(issue_fig, use_container_width=True)

with st.expander("View flagged records", expanded=not flagged.empty):
    if flagged.empty:
        st.write("No flagged records.")
    else:
        st.dataframe(flagged.drop(columns=["order_date_parsed"], errors="ignore"), use_container_width=True, hide_index=True)

with st.expander("View accepted records"):
    st.dataframe(clean.drop(columns=["order_date_parsed"], errors="ignore"), use_container_width=True, hide_index=True)

st.subheader("Export reports")
d1, d2 = st.columns(2)
with d1:
    st.download_button("Download accepted records", make_download_csv(clean), file_name="accepted_orders.csv", mime="text/csv", use_container_width=True)
with d2:
    st.download_button("Download issue report", make_download_csv(flagged), file_name="flagged_orders.csv", mime="text/csv", use_container_width=True)

st.caption("Demo project with synthetic order data. The validation rules and sample figures are illustrative, not connected to any real company system.")
