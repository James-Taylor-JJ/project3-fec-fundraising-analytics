"""
export_excel.py

Builds a formatted fundraising summary workbook:
  - "Donor Segments" tab: small vs. large dollar breakdown with a pie chart
  - "Monthly Totals" tab: fundraising over time with a line chart
  - "By State" tab: pivot-style SUMIF breakdown by state, conditional-formatted

Run this AFTER scripts/analyze_donors.py.

Usage:
    python scripts/export_excel.py

Note on macros: openpyxl cannot author VBA macros. See README.md for a
short VBA snippet to paste in manually if you want a literal macro button.
"""

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import PieChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT_XLSX = Path("output/fundraising_summary.xlsx")
FONT_NAME = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(name=FONT_NAME, bold=True, color="FFFFFF")
BODY_FONT = Font(name=FONT_NAME, size=10)
THIN = Side(style="thin", color="B7B7B7")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_header_row(ws, row=1):
    for cell in ws[row]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BORDER


def autosize(ws):
    for col_cells in ws.columns:
        length = max(len(str(c.value)) if c.value is not None else 0 for c in col_cells)
        ws.column_dimensions[get_column_letter(col_cells[0].column)].width = min(max(length + 2, 10), 40)


def write_df(ws, df: pd.DataFrame):
    ws.append(list(df.columns))
    for row in df.itertuples(index=False):
        ws.append(list(row))
    for row_cells in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row_cells:
            cell.font = BODY_FONT
            cell.border = BORDER
    style_header_row(ws)
    autosize(ws)


def build_segments_tab(wb, df: pd.DataFrame):
    ws = wb.active
    ws.title = "Donor Segments"
    write_df(ws, df)

    chart = PieChart()
    chart.title = "Total Raised by Donor Segment"
    total_col = df.columns.get_loc("total_raised") + 1
    data = Reference(ws, min_col=total_col, min_row=1, max_row=ws.max_row)
    cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "F2")


def build_monthly_tab(wb, df: pd.DataFrame):
    ws = wb.create_sheet("Monthly Totals")
    write_df(ws, df)

    chart = LineChart()
    chart.title = "Fundraising Over Time"
    chart.y_axis.title = "Total Raised ($)"
    total_col = df.columns.get_loc("total_raised") + 1
    data = Reference(ws, min_col=total_col, min_row=1, max_row=ws.max_row)
    cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "F2")


def build_state_tab(wb, geo: pd.DataFrame):
    ws = wb.create_sheet("By State")
    write_df(ws, geo)
    if "total_raised" in geo.columns:
        col_letter = get_column_letter(list(geo.columns).index("total_raised") + 1)
        rng = f"{col_letter}2:{col_letter}{ws.max_row}"
        ws.conditional_formatting.add(
            rng,
            ColorScaleRule(
                start_type="min", start_color="FFFFFF",
                end_type="max", end_color="1F4E78",
            ),
        )

    # Lookup helper: type a state abbreviation, INDEX/MATCH pulls total raised
    ws["H1"] = "State Lookup"
    ws["H1"].font = Font(name=FONT_NAME, bold=True)
    ws["G2"] = "Enter state (e.g. DE):"
    ws["H2"] = ""
    ws["H2"].fill = PatternFill("solid", fgColor="FFFF00")  # yellow = input cell
    state_col_letter = get_column_letter(list(geo.columns).index("contributor_state") + 1)
    raised_col_letter = col_letter
    ws["G3"] = "Total raised:"
    ws["H3"] = (
        f"=IFERROR(INDEX({raised_col_letter}2:{raised_col_letter}{ws.max_row},"
        f"MATCH(H2,{state_col_letter}2:{state_col_letter}{ws.max_row},0)),\"not found\")"
    )
    autosize(ws)


def main():
    segments = pd.read_csv("data/processed/donor_segments.csv")
    monthly = pd.read_csv("data/processed/monthly_totals.csv")
    geo = pd.read_csv("data/processed/geographic_totals.csv")

    wb = Workbook()
    build_segments_tab(wb, segments)
    build_monthly_tab(wb, monthly)
    build_state_tab(wb, geo)

    OUT_XLSX.parent.mkdir(exist_ok=True)
    wb.save(OUT_XLSX)
    print(f"Wrote {OUT_XLSX}")


if __name__ == "__main__":
    main()
