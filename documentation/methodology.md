# Methodology and limitations

1. Primary source: SEC EDGAR Company Facts XBRL API.
2. Use annual 10-K facts for the issuer's fiscal year, not calendar-year assumptions.
3. Annual duration facts are screened for approximately 300–400 days; instant facts are selected separately.
4. The latest filed matching fact is selected for each company/fiscal-year/tag. Review amendments and restatements before final publication.
5. Candidate US-GAAP tags are mapped in python/config.py. Inspect selected tags and validate against the corresponding 10-K.
6. Values are converted from USD to USD millions.
7. Free cash flow is operating cash flow minus the absolute value of capital expenditure.
8. EBITDA is not a standardized GAAP line item. When estimated as operating income plus depreciation and amortization, label it as an EBITDA proxy and document limitations.
9. Fiscal years do not align perfectly across issuers. Comparisons use issuer-reported fiscal years.
10. Missing facts remain NULL; never convert missing values to zero.
