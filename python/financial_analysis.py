from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "data" / "processed" / "annual_financials.csv"
OUTPUT_DIR = ROOT / "data" / "processed" / "analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE).sort_values(["ticker", "fiscal_year"]).copy()
summary = df.groupby("ticker").agg(
    total_revenue=("revenue", "sum"),
    total_net_income=("net_income", "sum"),
    average_net_margin=("net_profit_margin_pct", "mean"),
    average_operating_margin=("operating_margin_pct", "mean"),
    average_roa=("return_on_assets_pct", "mean"),
    total_operating_cash_flow=("operating_cash_flow", "sum"),
    total_capex=("capex", "sum"),
    total_free_cash_flow=("free_cash_flow", "sum")
).reset_index()
summary["weighted_net_margin_pct"] = (summary["total_net_income"] / summary["total_revenue"] * 100).round(2)
df["revenue_growth_pct"] = df.groupby("ticker")["revenue"].pct_change() * 100
df["net_income_growth_pct"] = df.groupby("ticker")["net_income"].pct_change() * 100
df["free_cash_flow_margin_pct"] = df["free_cash_flow"] / df["revenue"] * 100
percentage_columns = ["revenue_growth_pct", "net_income_growth_pct", "free_cash_flow_margin_pct"]
df[percentage_columns] = df[percentage_columns].round(2)
summary.to_csv(OUTPUT_DIR / "company_summary.csv", index=False)
df.to_csv(OUTPUT_DIR / "annual_company_analysis.csv", index=False)
print("\\n========== COMPANY PERFORMANCE SUMMARY ==========")
print(summary.round(2).to_string(index=False))
print("\\n========== ANALYSIS COMPLETED ==========")
print(f"Total records: {len(df)}")
print(f"Companies: {df['ticker'].nunique()}")
print(f"Output folder: {OUTPUT_DIR}")
print("1. company_summary.csv")
print("2. annual_company_analysis.csv")
