USE financial_analysis;

-- Run after python/database_loader.py completes.
-- Expected: 25 annual rows, 25 KPI rows, 300 source-audit rows.

SELECT 'annual_financials' AS table_name, COUNT(*) AS row_count
FROM annual_financials
UNION ALL
SELECT 'financial_kpis', COUNT(*) FROM financial_kpis
UNION ALL
SELECT 'financial_source_audit', COUNT(*) FROM financial_source_audit;

SELECT ticker, COUNT(*) AS fiscal_year_count,
       MIN(fiscal_year) AS first_fiscal_year,
       MAX(fiscal_year) AS last_fiscal_year
FROM annual_financials
GROUP BY ticker
ORDER BY ticker;

-- Expected: no duplicate company-year keys.
SELECT ticker, fiscal_year, COUNT(*) AS duplicate_count
FROM annual_financials
GROUP BY ticker, fiscal_year
HAVING COUNT(*) > 1;

-- Expected: no missing KPI records.
SELECT a.ticker, a.fiscal_year
FROM annual_financials a
LEFT JOIN financial_kpis k
  ON k.ticker = a.ticker AND k.fiscal_year = a.fiscal_year
WHERE k.ticker IS NULL;

-- Expected: 12 audit metrics per company-year.
SELECT a.ticker, a.fiscal_year, COUNT(s.metric_name) AS audit_metric_count
FROM annual_financials a
LEFT JOIN financial_source_audit s
  ON s.ticker = a.ticker AND s.fiscal_year = a.fiscal_year
GROUP BY a.ticker, a.fiscal_year
HAVING COUNT(s.metric_name) <> 12;

-- Expected: no rows, subject to rounding.
SELECT ticker, fiscal_year,
       ROUND(total_assets - total_liabilities - equity, 2) AS balance_check
FROM annual_financials
WHERE total_assets IS NOT NULL
  AND total_liabilities IS NOT NULL
  AND equity IS NOT NULL
  AND ABS(total_assets - total_liabilities - equity) > 0.01;
