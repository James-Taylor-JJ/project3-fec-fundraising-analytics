"""
streamlit_app.py

Interactive companion to the Tableau dashboard for the FEC fundraising
analysis. Deploy free on Streamlit Community Cloud (share.streamlit.io)
with main file path = streamlit_app.py.

Run locally:
    streamlit run streamlit_app.py
"""

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="FEC Fundraising Analytics", layout="wide")

st.title("Campaign Finance Fundraising Analytics")
st.caption("Individual contributions (FEC Schedule A) — donor segments, retention, geography, and small-dollar trend.")


@st.cache_data
def load_data():
    segments = pd.read_csv("data/processed/donor_segments.csv")
    trend = pd.read_csv("data/processed/small_dollar_trend.csv")
    geo = pd.read_csv("data/processed/geographic_totals.csv")
    monthly = pd.read_csv("data/processed/monthly_totals.csv")
    cohort_pct = pd.read_csv("data/processed/retention_cohort_pct.csv")
    return segments, trend, geo, monthly, cohort_pct


try:
    segments, trend, geo, monthly, cohort_pct = load_data()
except FileNotFoundError:
    st.error("No processed data found. Run fetch_fec_data.py -> load_to_sqlite.py -> analyze_donors.py first.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Total Raised", f"${segments['total_raised'].sum():,.0f}")
small_row = segments[segments["segment"] == "small_dollar"]
small_share = 100 * small_row["total_raised"].sum() / segments["total_raised"].sum() if len(small_row) else 0
col2.metric("Small-Dollar Share", f"{small_share:.1f}%")
col3.metric("Unique Donors", f"{int(segments['unique_donors'].sum()):,}")

st.subheader("Donor Segments")
fig1 = px.pie(segments, names="segment", values="total_raised")
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Small-Dollar Share Over Time")
fig2 = px.line(trend, x="contribution_month", y="small_dollar_pct", markers=True)
fig2.update_layout(yaxis_title="Small-dollar share (%)")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Fundraising Over Time")
fig3 = px.bar(monthly, x="contribution_month", y="total_raised")
st.plotly_chart(fig3, use_container_width=True)

st.subheader("Geographic Breakdown")
fig4 = px.choropleth(
    geo, locations="contributor_state", locationmode="USA-states",
    color="total_raised", scope="usa", color_continuous_scale="Blues",
)
st.plotly_chart(fig4, use_container_width=True)

st.subheader("Donor Retention Cohorts")
pivot = cohort_pct.pivot(index="cohort_month", columns="contribution_month", values="pct_retained")
st.dataframe(pivot.style.format("{:.0f}%", na_rep=""), use_container_width=True)
