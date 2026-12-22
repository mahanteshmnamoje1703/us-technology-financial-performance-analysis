from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = DATA_DIR / "analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
financials_file = DATA_DIR / "annual_financials.csv"
analysis_file = OUTPUT_DIR / "annual_company_analysis.csv"
summary_file = OUTPUT_DIR / "company_summary.csv"

df = pd.read_csv(financials_file)
analysis = pd.read_csv(analysis_file)
summary = pd.read_csv(summary_file)
output_file = OUTPUT_DIR / "Financial_Performance_Analysis.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Raw Data", index=False)
    analysis.to_excel(writer, sheet_name="Annual Analysis", index=False)
    summary.to_excel(writer, sheet_name="Company Summary", index=False)
    ranking = analysis[["ticker", "fiscal_year", "net_profit_margin_pct", "operating_margin_pct"]].copy()
    ranking["net_margin_rank"] = ranking.groupby("fiscal_year")["net_profit_margin_pct"].rank(method="min", ascending=False)
    ranking["operating_margin_rank"] = ranking.groupby("fiscal_year")["operating_margin_pct"].rank(method="min", ascending=False)
    ranking.to_excel(writer, sheet_name="Profitability Ranking", index=False)
    missing = df.isna().sum().reset_index()
    missing.columns = ["Metric", "Missing Values"]
    missing.to_excel(writer, sheet_name="Data Quality", index=False)

wb = load_workbook(output_file)
header_fill = PatternFill(fill_type="solid", fgColor="17365D")
header_font = Font(color="FFFFFF", bold=True)
for ws in wb.worksheets:
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for column_cells in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column_cells[0].column)
        for cell in column_cells:
            if cell.value is not None:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[column_letter].width = min(max(max_length + 3, 14), 32)

ws = wb["Company Summary"]
chart = BarChart()
chart.type = "bar"
chart.style = 10
chart.title = "Five-Year Total Revenue by Company"
chart.x_axis.title = "Revenue (USD Millions)"
chart.y_axis.title = "Company"
chart.height = 8
chart.width = 16
data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
categories = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
chart.add_data(data, titles_from_data=True)
chart.set_categories(categories)
ws.add_chart(chart, "K2")

margin_chart = BarChart()
margin_chart.type = "col"
margin_chart.style = 11
margin_chart.title = "Weighted Net Profit Margin"
margin_chart.y_axis.title = "Margin (%)"
margin_chart.x_axis.title = "Company"
margin_chart.height = 8
margin_chart.width = 16
margin_data = Reference(ws, min_col=10, min_row=1, max_row=ws.max_row)
margin_chart.add_data(margin_data, titles_from_data=True)
margin_chart.set_categories(categories)
ws.add_chart(margin_chart, "K18")
wb.save(output_file)
print("\\nEXCEL REPORT CREATED SUCCESSFULLY")
print(f"File: {output_file}")
print("\\nWorksheets:")
for sheet in wb.sheetnames:
    print("-", sheet)
