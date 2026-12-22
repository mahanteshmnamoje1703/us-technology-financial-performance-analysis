USE financial_analysis;

CREATE OR REPLACE VIEW vw_company_annual_performance AS
SELECT c.company_name, a.ticker, a.fiscal_year, a.period_end,
       a.revenue, a.net_income, a.operating_income,
       a.operating_cash_flow, a.capex, a.free_cash_flow,
       a.total_assets, a.total_liabilities, a.equity,
       k.net_profit_margin_pct, k.operating_margin_pct,
       k.ebitda_proxy, k.ebitda_margin_proxy_pct,
       k.revenue_growth_pct, k.asset_growth_pct, k.return_on_assets_pct
FROM annual_financials a
JOIN companies c ON c.ticker = a.ticker
LEFT JOIN financial_kpis k
  ON k.ticker = a.ticker AND k.fiscal_year = a.fiscal_year;

CREATE OR REPLACE VIEW vw_financial_source_audit AS
SELECT c.company_name, s.ticker, s.fiscal_year, s.metric_name,
       s.source_tag, s.source_basis, s.filing_date, s.accession_number
FROM financial_source_audit s
JOIN companies c ON c.ticker = s.ticker;
