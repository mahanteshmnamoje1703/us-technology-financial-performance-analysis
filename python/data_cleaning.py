"""SEC Company Facts extraction, cleaning and KPI calculations for FY2021-FY2025."""
import json
import pandas as pd
from python.config import COMPANIES, RAW_DIR, PROCESSED_DIR, START_FY, END_FY, TAGS, COMPANY_TAGS

EXPECTED_PERIOD_ENDS = {
    "AAPL": {2021:"2021-09-25", 2022:"2022-09-24", 2023:"2023-09-30", 2024:"2024-09-28", 2025:"2025-09-27"},
    "AMZN": {2021:"2021-12-31", 2022:"2022-12-31", 2023:"2023-12-31", 2024:"2024-12-31", 2025:"2025-12-31"},
    "GOOGL": {2021:"2021-12-31", 2022:"2022-12-31", 2023:"2023-12-31", 2024:"2024-12-31", 2025:"2025-12-31"},
    "MSFT": {2021:"2021-06-30", 2022:"2022-06-30", 2023:"2023-06-30", 2024:"2024-06-30", 2025:"2025-06-30"},
    "NVDA": {2021:"2021-01-31", 2022:"2022-01-30", 2023:"2023-01-29", 2024:"2024-01-28", 2025:"2025-01-26"},
}
VALID_FORMS = {"10-K", "10-K/A"}
DURATION_FIELDS = {
    "revenue", "cost_of_revenue", "operating_income", "net_income",
    "operating_cash_flow", "capex", "depreciation_amortization",
    "research_development", "selling_general_admin",
}

def get_usd_records(fact):
    if not fact:
        return []
    return fact.get("units", {}).get("USD", [])

def valid_annual_duration(item):
    start, end = item.get("start"), item.get("end")
    if not start or not end:
        return False
    days = (pd.to_datetime(end) - pd.to_datetime(start)).days
    return 300 <= days <= 400

def latest_record(records):
    if not records:
        return None
    return max(records, key=lambda item: (item.get("filed", ""), item.get("accn", "")))

def get_candidate_tags(ticker, field):
    overrides = COMPANY_TAGS.get(ticker, {})
    if field in overrides:
        return overrides[field]
    return TAGS.get(field, [])

def find_fiscal_period_end(ticker, fiscal_year):
    return EXPECTED_PERIOD_ENDS.get(ticker, {}).get(fiscal_year)

def select_fact(companyfacts, candidate_tags, period_end, duration):
    """Extract a fact using exact period-end plus annual-duration/instant screening."""
    usgaap = companyfacts.get("facts", {}).get("us-gaap", {})
    for tag in candidate_tags:
        fact = usgaap.get(tag)
        matches = []
        for item in get_usd_records(fact):
            if item.get("form") not in VALID_FORMS:
                continue
            if item.get("end") != period_end:
                continue
            if duration:
                if not valid_annual_duration(item):
                    continue
            elif item.get("start"):
                continue
            matches.append(item)
        selected = latest_record(matches)
        if selected:
            return {
                "value": selected.get("val"), "tag": tag,
                "filed": selected.get("filed"), "accn": selected.get("accn"),
                "basis": "reported",
            }
    return {"value": None, "tag": None, "filed": None, "accn": None, "basis": "missing"}

def add_result_to_row(row, field, result):
    row[field] = result["value"]
    row[f"{field}_tag"] = result["tag"]
    row[f"{field}_basis"] = result["basis"]
    row[f"{field}_filing_date"] = result["filed"]
    row[f"{field}_accession"] = result["accn"]

def derive_amazon_liabilities(row):
    """Amazon liabilities are derived as assets minus equity."""
    assets, equity = row.get("total_assets"), row.get("equity")
    if pd.notna(assets) and pd.notna(equity):
        row["total_liabilities"] = assets - equity
        row["total_liabilities_tag"] = "Derived: Assets - StockholdersEquity"
        row["total_liabilities_basis"] = "derived"
    else:
        row["total_liabilities"] = None
        row["total_liabilities_basis"] = "missing"

def derive_microsoft_da(companyfacts, period_end):
    """Microsoft D&A proxy = depreciation + amortization of intangible assets."""
    depreciation = select_fact(companyfacts, ["Depreciation"], period_end, True)
    amortization = select_fact(companyfacts, ["AmortizationOfIntangibleAssets"], period_end, True)
    if depreciation["value"] is None or amortization["value"] is None:
        return None
    return {
        "value": depreciation["value"] + amortization["value"],
        "tag": "Derived: Depreciation + AmortizationOfIntangibleAssets",
        "filed": max(depreciation["filed"] or "", amortization["filed"] or "") or None,
        "accn": None,
        "basis": "derived_proxy",
    }

def get_alphabet_depreciation(companyfacts, period_end):
    """Extract Alphabet depreciation only, not complete D&A."""
    result = select_fact(companyfacts, ["Depreciation"], period_end, True)
    if result["value"] is not None:
        result["tag"] = "Depreciation (not full D&A)"
        result["basis"] = "depreciation_only"
    return result

def build_company_data():
    output = []
    for ticker, company in COMPANIES.items():
        path = RAW_DIR / f"{ticker.lower()}_companyfacts.json"
        if not path.exists():
            print(f"Missing SEC file: {path}")
            continue
        print(f"Processing {ticker}...")
        companyfacts = json.loads(path.read_text(encoding="utf-8"))
        for fiscal_year in range(START_FY, END_FY + 1):
            period_end = find_fiscal_period_end(ticker, fiscal_year)
            if not period_end:
                print(f"WARNING: Missing period mapping for {ticker} FY{fiscal_year}")
                continue
            row = {"ticker": ticker, "company_name": company["name"], "fiscal_year": fiscal_year, "period_end": period_end}
            for field in TAGS:
                result = select_fact(companyfacts, get_candidate_tags(ticker, field), period_end, field in DURATION_FIELDS)
                add_result_to_row(row, field, result)
            if ticker == "AMZN" and row["total_liabilities"] is None:
                derive_amazon_liabilities(row)
            if ticker == "MSFT":
                da_result = derive_microsoft_da(companyfacts, period_end)
                if da_result:
                    add_result_to_row(row, "depreciation_amortization", da_result)
            if ticker == "GOOGL":
                depreciation_result = get_alphabet_depreciation(companyfacts, period_end)
                add_result_to_row(row, "depreciation_amortization", depreciation_result)
            output.append(row)
    return output

def calculate_kpis(df):
    """Calculate financial performance indicators and database-loader fields."""
    for field in TAGS:
        df[field] = pd.to_numeric(df[field], errors="coerce") / 1_000_000
    df["capex"] = df["capex"].abs()
    df["free_cash_flow"] = df["operating_cash_flow"] - df["capex"]
    df["total_operating_costs_proxy"] = df["revenue"] - df["operating_income"]
    df["ebitda_proxy"] = df["operating_income"] + df["depreciation_amortization"]
    incomplete_da = df["depreciation_amortization_basis"] == "depreciation_only"
    df.loc[incomplete_da, "ebitda_proxy"] = None
    df["net_profit_margin_pct"] = df["net_income"] / df["revenue"] * 100
    df["operating_margin_pct"] = df["operating_income"] / df["revenue"] * 100
    df["ebitda_margin_proxy_pct"] = df["ebitda_proxy"] / df["revenue"] * 100
    df["debt_to_equity_proxy"] = None
    df = df.sort_values(["ticker", "fiscal_year"]).reset_index(drop=True)
    df["revenue_growth_pct"] = df.groupby("ticker")["revenue"].pct_change(fill_method=None) * 100
    df["asset_growth_pct"] = df.groupby("ticker")["total_assets"].pct_change(fill_method=None) * 100
    prior_assets = df.groupby("ticker")["total_assets"].shift(1)
    df["average_assets"] = (df["total_assets"] + prior_assets) / 2
    df.loc[prior_assets.isna(), "average_assets"] = None
    df["return_on_assets_pct"] = df["net_income"] / df["average_assets"] * 100
    return df

def validate_output(df):
    print("\\n" + "=" * 65)
    print("FINANCIAL DATA VALIDATION")
    print("=" * 65)
    print(f"\\nTotal records: {len(df)}")
    print("\\nFiscal periods:")
    print(df[["ticker", "fiscal_year", "period_end"]].to_string(index=False))
    print("\\nMissing values by company:")
    print(df.groupby("ticker")[["revenue", "capex", "total_assets", "total_liabilities", "research_development", "depreciation_amortization"]].apply(lambda x: x.isna().sum()).to_string())
    print("\\nD&A calculation basis:")
    print(df.groupby(["ticker", "depreciation_amortization_basis"], dropna=False).size().to_string())
    duplicates = df.duplicated(subset=["ticker", "fiscal_year"])
    if duplicates.any():
        print("\\nERROR: Duplicate company-year records.")
    else:
        print("\\nPASS: No duplicate company-year records.")
    period_errors = []
    for _, row in df.iterrows():
        expected = EXPECTED_PERIOD_ENDS.get(row["ticker"], {}).get(int(row["fiscal_year"]))
        if row["period_end"] != expected:
            period_errors.append((row["ticker"], row["fiscal_year"], row["period_end"], expected))
    if period_errors:
        print("\\nERROR: Fiscal period mismatches:")
        for error in period_errors:
            print(error)
    else:
        print("\\nPASS: All fiscal period dates match the mapping.")
    expected_rows = len(COMPANIES) * (END_FY - START_FY + 1)
    if len(df) == expected_rows:
        print(f"\\nPASS: {expected_rows} company-year records.")
    else:
        print(f"\\nWARNING: Expected {expected_rows} records; found {len(df)}.")

def main():
    output = build_company_data()
    df = pd.DataFrame(output)
    if df.empty:
        raise SystemExit("No financial data extracted. Check SEC Company Facts JSON files.")
    df = calculate_kpis(df)
    output_path = PROCESSED_DIR / "annual_financials.csv"
    df.to_csv(output_path, index=False)
    validate_output(df)
    print("\\n" + "=" * 65)
    print("DATA EXTRACTION COMPLETED")
    print("=" * 65)
    print(f"\\nSaved file: {output_path}")
    print("\\nReview the financial values before MySQL loading.")

if __name__ == "__main__":
    main()
