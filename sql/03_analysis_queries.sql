USE financial_analysis;

-- 1. Annual revenue comparison
SELECT c.company_name, a.ticker, a.fiscal_year, a.revenue
FROM annual_financials a
JOIN companies c ON c.ticker = a.ticker
ORDER BY a.fiscal_year, a.revenue DESC;

-- 2. Revenue growth calculated with LAG
WITH revenue_series AS (
    SELECT ticker, fiscal_year, revenue,
           LAG(revenue) OVER (PARTITION BY ticker ORDER BY fiscal_year) AS prior_revenue
    FROM annual_financials
)
SELECT ticker, fiscal_year, revenue, prior_revenue,
       ROUND((revenue - prior_revenue) / NULLIF(prior_revenue, 0) * 100, 2) AS revenue_growth_pct
FROM revenue_series
ORDER BY ticker, fiscal_year;

-- 3. Net and operating margin ranking by fiscal year
SELECT ticker, fiscal_year, net_profit_margin_pct, operating_margin_pct,
       RANK() OVER (PARTITION BY fiscal_year ORDER BY net_profit_margin_pct DESC) AS net_margin_rank,
       RANK() OVER (PARTITION BY fiscal_year ORDER BY operating_margin_pct DESC) AS operating_margin_rank
FROM financial_kpis
ORDER BY fiscal_year, net_margin_rank;

-- 4. Cash flow and capex
SELECT ticker, fiscal_year, operating_cash_flow, capex, free_cash_flow
FROM annual_financials
ORDER BY ticker, fiscal_year;

-- 5. Balance sheet reconciliation
SELECT ticker, fiscal_year, total_assets, total_liabilities, equity,
       ROUND(total_assets - total_liabilities - equity, 2) AS balance_check
FROM annual_financials
ORDER BY ticker, fiscal_year;

-- 6. Weighted five-year net profit margin
SELECT a.ticker,
       SUM(a.revenue) AS total_revenue,
       SUM(a.net_income) AS total_net_income,
       ROUND(SUM(a.net_income) / NULLIF(SUM(a.revenue), 0) * 100, 2) AS weighted_net_profit_margin_pct
FROM annual_financials a
GROUP BY a.ticker
ORDER BY weighted_net_profit_margin_pct DESC;
