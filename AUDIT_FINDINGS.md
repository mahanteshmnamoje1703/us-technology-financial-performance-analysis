# Project Audit Findings

## Passed on the processed CSV
- 25 rows and 25 unique ticker/fiscal-year combinations.
- Revenue, net income, operating income, operating cash flow, assets, liabilities, and equity are populated for all 25 rows.
- One capex and one free-cash-flow value are missing, consistent with the NVIDIA FY2021 limitation.
- Five first-year revenue-growth values and five first-year ROA values are blank because prior-year comparison/opening assets are unavailable.
- Net profit margin, operating margin, free cash flow, and assets-liabilities-equity reconciliation formulas passed checks against the processed CSV.

## Issues and limitations
1. SQL and Python database names were aligned to `financial_analysis`.
2. SQL table definitions were aligned to the loader's five-table design.
3. An actual `.env` file must remain local and must never be distributed. Rotate the MySQL password if it was exposed.
4. Virtual environments and Python cache files are excluded from the repository.
5. The CSV stores `revenue_growth_pct` in percentage points (for example, 7.7938 means 7.7938%). Check the imported Power BI field before applying any scaling.
6. Alphabet's EBITDA proxy is intentionally excluded because the available D&A field is depreciation-only.
7. SEC duration facts are filtered to 300–400 days and exact period ends; exact annual start-date matching is not yet established.

## Current status
The project has been cleaned and structurally checked. It is not fully source-audited. Verify selected figures against issuer 10-K filings and run the Power BI model in Power BI Desktop before describing the deliverables as fully validated.
