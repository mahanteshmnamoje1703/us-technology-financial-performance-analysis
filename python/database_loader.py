from pathlib import Path
from decimal import Decimal
from getpass import getpass
import os
import pandas as pd
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_ROOT / "data" / "processed" / "annual_financials.csv"
load_dotenv(PROJECT_ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "database": "financial_analysis",
}

FINANCIAL_COLUMNS = [
    "revenue", "cost_of_revenue", "operating_income", "net_income",
    "operating_cash_flow", "capex", "free_cash_flow", "total_assets",
    "total_liabilities", "equity", "depreciation_amortization",
    "research_development", "selling_general_admin",
]
KPI_COLUMNS = [
    "net_profit_margin_pct", "operating_margin_pct", "ebitda_proxy",
    "ebitda_margin_proxy_pct", "revenue_growth_pct", "asset_growth_pct",
    "average_assets", "return_on_assets_pct",
]
AUDIT_METRICS = [
    "revenue", "cost_of_revenue", "operating_income", "net_income",
    "operating_cash_flow", "capex", "total_assets", "total_liabilities",
    "equity", "depreciation_amortization", "research_development",
    "selling_general_admin",
]

def db_number(value):
    if pd.isna(value):
        return None
    return Decimal(str(value))

def db_text(value):
    if pd.isna(value) or str(value).strip() == "":
        return None
    return str(value)

def db_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return None
    return pd.to_datetime(value).date()

def validate_csv(df):
    required = {"ticker", "fiscal_year", "period_end", *FINANCIAL_COLUMNS, *KPI_COLUMNS}
    for metric in AUDIT_METRICS:
        required.update({f"{metric}_tag", f"{metric}_basis", f"{metric}_filing_date", f"{metric}_accession"})
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError("CSV is missing required columns:\\n" + "\\n".join(missing))
    if df.duplicated(["ticker", "fiscal_year"]).any():
        raise ValueError("Duplicate company-year records found.")
    if len(df) != 25:
        raise ValueError(f"Expected 25 company-year records, found {len(df)}.")

def build_financial_rows(df):
    columns = ["ticker", "fiscal_year", "period_end", *FINANCIAL_COLUMNS]
    rows = []
    for _, row in df.iterrows():
        values = [db_text(row["ticker"]), int(row["fiscal_year"]), db_date(row["period_end"])]
        values.extend(db_number(row[column]) for column in FINANCIAL_COLUMNS)
        rows.append(tuple(values))
    return rows

def build_kpi_rows(df):
    rows = []
    for _, row in df.iterrows():
        values = [db_text(row["ticker"]), int(row["fiscal_year"])]
        values.extend(db_number(row[column]) for column in KPI_COLUMNS)
        rows.append(tuple(values))
    return rows

def build_audit_rows(df):
    rows = []
    for _, row in df.iterrows():
        ticker = db_text(row["ticker"])
        fiscal_year = int(row["fiscal_year"])
        for metric in AUDIT_METRICS:
            rows.append((
                ticker, fiscal_year, metric, db_text(row[f"{metric}_tag"]),
                db_text(row[f"{metric}_basis"]), db_date(row[f"{metric}_filing_date"]),
                db_text(row[f"{metric}_accession"]),
            ))
    return rows

def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Processed CSV not found: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)
    validate_csv(df)
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        password = getpass("Enter MySQL root password: ")
    DB_CONFIG["password"] = password
    connection = None
    cursor = None
    try:
        print("\\nConnecting to MySQL...")
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("Connected to financial_analysis.")
        cursor.execute("SELECT ticker FROM companies")
        existing_companies = {row[0] for row in cursor.fetchall()}
        required_companies = set(df["ticker"].unique())
        missing_companies = required_companies - existing_companies
        if missing_companies:
            raise ValueError(f"Companies missing from MySQL: {missing_companies}")
        financial_columns = ["ticker", "fiscal_year", "period_end", *FINANCIAL_COLUMNS]
        financial_sql = f"""
            INSERT INTO annual_financials ({", ".join(financial_columns)})
            VALUES ({", ".join(["%s"] * len(financial_columns))})
            ON DUPLICATE KEY UPDATE
            {", ".join(f"{column}=VALUES({column})" for column in financial_columns if column not in ("ticker", "fiscal_year"))}
        """
        financial_rows = build_financial_rows(df)
        cursor.executemany(financial_sql, financial_rows)
        kpi_columns = ["ticker", "fiscal_year", *KPI_COLUMNS]
        kpi_sql = f"""
            INSERT INTO financial_kpis ({", ".join(kpi_columns)})
            VALUES ({", ".join(["%s"] * len(kpi_columns))})
            ON DUPLICATE KEY UPDATE
            {", ".join(f"{column}=VALUES({column})" for column in KPI_COLUMNS)}
        """
        kpi_rows = build_kpi_rows(df)
        cursor.executemany(kpi_sql, kpi_rows)
        audit_sql = """
            INSERT INTO financial_source_audit
            (ticker, fiscal_year, metric_name, source_tag, source_basis, filing_date, accession_number)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE source_tag=VALUES(source_tag),
                source_basis=VALUES(source_basis), filing_date=VALUES(filing_date),
                accession_number=VALUES(accession_number)
        """
        audit_rows = build_audit_rows(df)
        cursor.executemany(audit_sql, audit_rows)
        connection.commit()
        print("\\nIMPORT COMPLETED SUCCESSFULLY")
        print("--------------------------------")
        print(f"Financial records processed: {len(financial_rows)}")
        print(f"KPI records processed:       {len(kpi_rows)}")
        print(f"Audit records processed:     {len(audit_rows)}")
        for table in ("annual_financials", "financial_kpis", "financial_source_audit"):
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            print(f"{table} rows in DB:", cursor.fetchone()[0])
        cursor.execute("SELECT ticker, COUNT(*) FROM annual_financials GROUP BY ticker ORDER BY ticker")
        print("\\nRecords by company:")
        for ticker, count in cursor.fetchall():
            print(f"{ticker}: {count}")
    except (Error, Exception):
        if connection and connection.is_connected():
            connection.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
        print("\\nMySQL connection closed.")

if __name__ == "__main__":
    main()
