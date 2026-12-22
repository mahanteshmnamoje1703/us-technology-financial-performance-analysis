# Power BI Static Review

## Checks completed
- Opened the PBIX container and parsed its report-definition JSON successfully.
- Confirmed four report pages: Executive Overview, Revenue and Profitability, Cash Flow and Balance Sheet, and Company Comparison.
- Counted 27 visual definitions across the four pages.
- Confirmed the PBIX in the project archive is byte-for-byte identical to the separately uploaded PBIX.
- Confirmed report visual bindings use the Annual Analysis table.

## Findings requiring attention
1. powerbi/measures.dax documents measures against a table named annual_financials, while PBIX visual bindings use Annual Analysis. The file is not an exact export of the report's model measures.
2. PBIX visual bindings reference measures including Revenue Growth Corrected (%), Weighted Net Profit Margin, Average Net Profit Margin (%), Operating Margin (%), Return on Assets (%), Total Revenue (USD Bn), Total Net Income (USD Bn), and Profitability Leader. The supplied measures.dax file does not define all these names.
3. Static inspection cannot evaluate DAX, verify relationships, refresh data, or confirm slicer interactions. Those require Power BI Desktop.

## Revenue-growth check
The CSV stores revenue_growth_pct in percentage points (for example, 7.7938 means 7.7938%). The PBIX visual references Revenue Growth Corrected (%), but its expression cannot be verified from report-definition JSON alone. Divide by 100 if the imported value is 7.7938; do not divide if it is already 0.077938.

## Verdict
Report structure passed; DAX/model runtime was not verified. Do not describe the PBIX as fully validated until opened, refreshed, and interacted with in Power BI Desktop.
