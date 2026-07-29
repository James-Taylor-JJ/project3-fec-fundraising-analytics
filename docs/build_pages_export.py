"""
docs/build_pages_export.py

Generates a static, self-contained Plotly HTML file at docs/index.html.
Enable GitHub Pages (Settings -> Pages -> Source: main branch, /docs) to get
a live URL: https://<username>.github.io/<repo-name>/

Run from the repo root after scripts/analyze_donors.py:
    python docs/build_pages_export.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.io as pio

segments = pd.read_csv("data/processed/donor_segments.csv")
trend = pd.read_csv("data/processed/small_dollar_trend.csv")
monthly = pd.read_csv("data/processed/monthly_totals.csv")

fig1 = px.pie(segments, names="segment", values="total_raised", title="Donor Segments")
fig2 = px.line(trend, x="contribution_month", y="small_dollar_pct", markers=True, title="Small-Dollar Share Over Time")
fig3 = px.bar(monthly, x="contribution_month", y="total_raised", title="Fundraising Over Time")

html_parts = [
    "<html><head><title>FEC Fundraising Analytics</title></head><body>",
    "<h1>Campaign Finance Fundraising Analytics</h1>",
    pio.to_html(fig1, full_html=False, include_plotlyjs="cdn"),
    pio.to_html(fig2, full_html=False, include_plotlyjs=False),
    pio.to_html(fig3, full_html=False, include_plotlyjs=False),
    "</body></html>",
]

Path("docs/index.html").write_text("\n".join(html_parts))
print("Wrote docs/index.html — enable GitHub Pages (Settings > Pages > /docs) to publish it.")
