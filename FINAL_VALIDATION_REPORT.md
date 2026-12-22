# Final Project Validation Report

## Automated checks completed
- Project ZIP extraction and integrity: PASS.
- Python source syntax compilation: PASS.
- Python cleaning pipeline using bundled SEC Company Facts JSON: PASS.
- Cleaned dataset: 25 rows, five companies, five fiscal years each.
- Duplicate (ticker, fiscal_year) keys: 0.
- Issuer-specific fiscal-year end dates: matched the project's mapping.
- Balance-sheet reconciliation (assets - liabilities - equity): PASS for all 25 rows.
- Free-cash-flow reconciliation (operating cash flow - absolute capex): PASS where capex is available.
- PBIX container integrity: PASS.

## Corrections made
1. Replaced the mismatched PyMySQL dependency with mysql-connector-python, matching the loader import.
2. Added local .env loading to database_loader.py.
3. Added idempotent seed rows for the five companies to sql/02_create_tables.sql.

## Checks not executed in this workspace
- MySQL import and SQL query execution: NOT RUN; a local MySQL server was not available.
- Power BI Desktop refresh, DAX evaluation, and visual interaction: NOT RUN; Power BI Desktop was unavailable.
- Filing-level SEC verification of exact annual start/end periods and selected reported values: NOT COMPLETE.

## Data caveats
- Amazon R&D is unavailable in the current extraction.
- NVIDIA FY2021 capex and free cash flow are unavailable; retained as NULL.
- Alphabet EBITDA proxy is intentionally NULL because available D&A is depreciation-only.
- SG&A is unavailable in some company-year rows.
- Debt-to-equity is not calculated because a consistent interest-bearing debt measure was not established.
- First-year growth and ROA comparisons are NULL where prior-year/opening asset values are unavailable.
- Issuer fiscal years are not identical calendar-year periods.

## Result
Python syntax and dataset-level checks passed. The project is not fully end-to-end verified until MySQL execution, Power BI Desktop refresh, and filing-level SEC checks are completed locally.

After loading MySQL, run sql/05_post_load_validation.sql to check row counts, missing KPI records, duplicate keys, audit coverage, and balance-sheet reconciliation.
