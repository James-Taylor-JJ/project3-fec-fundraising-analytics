# FEC Campaign Finance / Fundraising Analytics Dashboard

Analyzes individual campaign contributions to one committee/cycle to segment donors, measure small-dollar share and retention, and map fundraising geography.

## The Problem

Fundraising teams need to know their donor "universe": how much comes from small-dollar vs. major donors, whether small-dollar share is growing, which donors keep giving vs. give once, and where the money is coming from geographically. This project builds that segmentation from raw FEC contribution records — donor segments, a retention cohort table, geographic and monthly aggregation, and a small-dollar trend line.

## Data Source

**OpenFEC API** (individual contributions, Schedule A): https://api.open.fec.gov/v1/schedules/schedule_a/
API docs / get a free key: https://api.data.gov/signup/
Alternative for a bigger pull: **FEC bulk data downloads** — https://www.fec.gov/data/browse-data/?tab=bulk-data

This project is scoped to one committee and one two-year election cycle to keep it a manageable weekend-sized dataset — see `scripts/fetch_fec_data.py`.

## Tech Used

- **Python** (pandas, requests) — API pagination, donor segmentation, cohort/retention analysis
- **SQL** (SQLite) — donor segments, geographic and monthly aggregation, retention cohort query
- **Excel** (openpyxl) — formatted summary workbook with a pie chart, line chart, and INDEX/MATCH state lookup
- **Tableau Public** — fundraising over time, donor-segment breakdown, geographic map, small-dollar trend

## Dashboard

![Fundraising dashboard screenshot](dashboard/screenshots/dashboard.png)

**Live Tableau dashboard:** [add your published Tableau Public link here]

**Live interactive app (Streamlit):** [add your Streamlit Community Cloud link here]

**Static Plotly export (GitHub Pages):** [add your https://username.github.io/repo-name/ link here]

**Notebook (renders inline on GitHub):** [notebooks/analysis.ipynb](notebooks/analysis.ipynb)

## Key Findings

_Replace with your actual numbers once you've run the pipeline:_

- Small-dollar donors (≤$200) made up X% of total dollars raised but Y% of unique donors
- Small-dollar share [grew/shrank] from X% to Y% over the observed period
- Repeat donors gave $X on average, vs. $Y for one-time donors — a Z-times difference
- [State] was the top-raising state at $X, [N]% of total
- Donor retention dropped to X% by the third month after a donor's first gift

## How to Reproduce

```bash
# 1. Set up environment
python -m venv venv && source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# 2. Get a free OpenFEC API key: https://api.data.gov/signup/
export FEC_API_KEY=your_key_here          # or put FEC_API_KEY=... in a .env file

# 3. Pick a committee and cycle, then pull contributions
#    Find a committee_id: https://www.fec.gov/data/committees/
python scripts/fetch_fec_data.py --committee-id C00401224 --cycle 2024 --max-pages 50

# 4. Load into SQLite
python scripts/load_to_sqlite.py --input data/raw/contributions.csv

# 5. Run the SQL queries (optional, for exploration)
sqlite3 fec_contributions.db < sql/queries.sql

# 6. Run the donor segmentation / cohort analysis
python scripts/analyze_donors.py

# 7. Export the formatted Excel workbook
python scripts/export_excel.py

# 8. (Optional) Build the static Plotly export for GitHub Pages
python docs/build_pages_export.py

# 9. Run the interactive Streamlit app locally
streamlit run streamlit_app.py
```

**Want a literal VBA macro in the workbook** (not just formulas)? See [MACROS.md](MACROS.md) — openpyxl can't author VBA, so that's a short manual step in Excel.

### Publishing checklist

- [ ] Import the `data/processed/*.csv` files into **Tableau Public**, build the fundraising/geography/segment views, publish, and paste the link above
- [ ] Take a screenshot of the published dashboard, save to `dashboard/screenshots/dashboard.png`
- [ ] Push this repo to GitHub — the notebook in `notebooks/` renders automatically
- [ ] Enable **GitHub Pages** (Settings → Pages → Source: `main` branch, `/docs` folder) after running `docs/build_pages_export.py`
- [ ] Deploy on **Streamlit Community Cloud** (share.streamlit.io), main file = `streamlit_app.py`
- [ ] Pin this repo on your GitHub profile

**Note:** never commit your `FEC_API_KEY` — it's excluded via `.gitignore` (`.env`). If you fork/share this repo, use environment variables or Streamlit's secrets manager for deployment.
