# US Technology Companies – Financial Performance Analysis

A portfolio analytics project comparing Apple, Microsoft, Alphabet, Amazon, and NVIDIA across issuer fiscal years FY2021–FY2025.

## Objective
Analyze revenue growth, profitability, cash generation, and balance-sheet trends using public SEC-reported financial information, then communicate the findings through Python, MySQL, SQL, Excel, and Power BI.

## Technology
- Python and pandas
- SEC EDGAR Company Facts API
- MySQL 8 and SQL
- Microsoft Excel
- Power BI

## Companies
| Company | Ticker | CIK |
|---|---|---|
| Apple Inc. | AAPL | 0000320193 |
| Microsoft Corporation | MSFT | 0000789019 |
| Alphabet Inc. | GOOGL | 0001652044 |
| Amazon.com, Inc. | AMZN | 0001018724 |
| NVIDIA Corporation | NVDA | 0001045810 |

## Project structure
- `python/` — SEC data download, cleaning, KPI calculations, database loading, and analysis exports.
- `sql/` — database schema, analytical queries, views, and post-load validation.
- `data/processed/` — curated financial CSV outputs.
- `documentation/` — methodology and data dictionary.
- `powerbi/` — dashboard documentation, DAX notes, and static review.
- `excel/` — workbook documentation.

## Dashboard pages
1. Executive Overview
2. Revenue and Profitability
3. Cash Flow and Balance Sheet
4. Company Comparison

The PBIX report was included in the reviewed downloadable project ZIP. It is not embedded as a binary file in this GitHub commit; add it from the ZIP through GitHub's web upload if you want it directly visible here.

## Data scope and units
The analytical dataset contains 25 company-year observations (five companies × five fiscal years). Financial values are stored in USD millions unless otherwise stated. Each issuer's fiscal year is used; fiscal-year periods are not identical calendar-year windows.

## Important data caveats
- Amazon R&D values are unavailable in the current extraction.
- NVIDIA FY2021 capex and free cash flow are unavailable and remain NULL, not zero.
- Alphabet's EBITDA proxy is intentionally unavailable because the selected D&A input is depreciation-only.
- SG&A is unavailable for some company-year observations.
- Debt-to-equity is not calculated because a consistent interest-bearing debt measure was not established.
- First-year growth and ROA comparisons are unavailable where a prior-year or opening-asset comparator is missing.
- The SEC annual-duration selection currently screens for 300–400 day durations and exact period ends; exact filing-period start dates and selected figures still require filing-level checks.

## Setup
1. Install Python 3.10+ and MySQL 8.
2. Create a virtual environment and install requirements with `pip install -r requirements.txt`.
3. Copy `.env.example` to a local `.env` file and configure MySQL credentials and an SEC user agent.
4. Run `sql/01_create_database.sql` and `sql/02_create_tables.sql`.
5. Download SEC facts with `python -m python.sec_downloader`.
6. Run `python -m python.data_cleaning`.
7. Load the processed data with `python -m python.database_loader`.
8. Run `sql/03_analysis_queries.sql`, `sql/04_create_views.sql`, and `sql/05_post_load_validation.sql`.

## Validation status
See `AUDIT_FINDINGS.md` and `FINAL_VALIDATION_REPORT.md`. Python syntax, dataset structure, and selected arithmetic checks are documented as passed. Live MySQL execution, Power BI Desktop refresh/DAX evaluation, and full SEC filing-level verification remain pending.

## Security
Never commit `.env`, passwords, access tokens, virtual environments, or raw SEC JSON downloads. The repository includes only a placeholder `.env.example`.

## Disclaimer
Educational portfolio project. Not investment advice.
