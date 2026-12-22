USE financial_analysis;

CREATE TABLE IF NOT EXISTS companies (
    ticker VARCHAR(10) PRIMARY KEY,
    company_name VARCHAR(150) NOT NULL,
    cik CHAR(10) NOT NULL
);

CREATE TABLE IF NOT EXISTS annual_financials (
    ticker VARCHAR(10) NOT NULL,
    fiscal_year SMALLINT NOT NULL,
    period_end DATE NULL,
    revenue DECIMAL(20,2) NULL,
    cost_of_revenue DECIMAL(20,2) NULL,
    operating_income DECIMAL(20,2) NULL,
    net_income DECIMAL(20,2) NULL,
    operating_cash_flow DECIMAL(20,2) NULL,
    capex DECIMAL(20,2) NULL,
    free_cash_flow DECIMAL(20,2) NULL,
    total_assets DECIMAL(20,2) NULL,
    total_liabilities DECIMAL(20,2) NULL,
    equity DECIMAL(20,2) NULL,
    depreciation_amortization DECIMAL(20,2) NULL,
    research_development DECIMAL(20,2) NULL,
    selling_general_admin DECIMAL(20,2) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ticker, fiscal_year),
    CONSTRAINT fk_annual_company FOREIGN KEY (ticker) REFERENCES companies(ticker)
);

CREATE TABLE IF NOT EXISTS financial_kpis (
    ticker VARCHAR(10) NOT NULL,
    fiscal_year SMALLINT NOT NULL,
    net_profit_margin_pct DECIMAL(14,6) NULL,
    operating_margin_pct DECIMAL(14,6) NULL,
    ebitda_proxy DECIMAL(20,2) NULL,
    ebitda_margin_proxy_pct DECIMAL(14,6) NULL,
    revenue_growth_pct DECIMAL(14,6) NULL,
    asset_growth_pct DECIMAL(14,6) NULL,
    average_assets DECIMAL(20,2) NULL,
    return_on_assets_pct DECIMAL(14,6) NULL,
    PRIMARY KEY (ticker, fiscal_year),
    CONSTRAINT fk_kpi_annual FOREIGN KEY (ticker, fiscal_year)
        REFERENCES annual_financials(ticker, fiscal_year)
);

CREATE TABLE IF NOT EXISTS data_quality_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL,
    fiscal_year SMALLINT NOT NULL,
    metric_name VARCHAR(80) NOT NULL,
    issue_description TEXT NOT NULL,
    resolution TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS financial_source_audit (
    ticker VARCHAR(10) NOT NULL,
    fiscal_year SMALLINT NOT NULL,
    metric_name VARCHAR(80) NOT NULL,
    source_tag VARCHAR(150) NULL,
    source_basis VARCHAR(100) NULL,
    filing_date DATE NULL,
    accession_number VARCHAR(30) NULL,
    PRIMARY KEY (ticker, fiscal_year, metric_name),
    CONSTRAINT fk_audit_annual FOREIGN KEY (ticker, fiscal_year)
        REFERENCES annual_financials(ticker, fiscal_year)
);

-- Seed company master data required by python.database_loader.
INSERT INTO companies (ticker, company_name, cik) VALUES
    ('AAPL', 'Apple Inc.', '0000320193'),
    ('MSFT', 'Microsoft Corporation', '0000789019'),
    ('GOOGL', 'Alphabet Inc.', '0001652044'),
    ('AMZN', 'Amazon.com, Inc.', '0001018724'),
    ('NVDA', 'NVIDIA Corporation', '0001045810')
ON DUPLICATE KEY UPDATE
    company_name = VALUES(company_name),
    cik = VALUES(cik);
