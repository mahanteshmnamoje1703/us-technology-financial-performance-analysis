from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

COMPANIES = {
    "AAPL": {"name": "Apple Inc.", "cik": "0000320193"},
    "MSFT": {"name": "Microsoft Corporation", "cik": "0000789019"},
    "GOOGL": {"name": "Alphabet Inc.", "cik": "0001652044"},
    "AMZN": {"name": "Amazon.com, Inc.", "cik": "0001018724"},
    "NVDA": {"name": "NVIDIA Corporation", "cik": "0001045810"},
}
START_FY = 2021
END_FY = 2025

TAGS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenues"],
    "cost_of_revenue": ["CostOfRevenue", "CostOfGoodsAndServicesSold"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "total_assets": ["Assets"],
    "total_liabilities": ["Liabilities"],
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "depreciation_amortization": ["DepreciationDepletionAndAmortization", "DepreciationDepletionAndAmortizationPropertyPlantAndEquipment", "DepreciationAmortizationAndAccretionNet"],
    "research_development": ["ResearchAndDevelopmentExpense"],
    "selling_general_admin": ["SellingGeneralAndAdministrativeExpense"],
}

COMPANY_TAGS = {
    "AMZN": {
        "capex": ["PaymentsToAcquireProductiveAssets"],
        "depreciation_amortization": ["DepreciationDepletionAndAmortization"],
        "total_liabilities": [],
        "research_development": [],
    },
    "NVDA": {
        "capex": ["PaymentsToAcquireProductiveAssets"],
        "total_liabilities": ["Liabilities"],
        "research_development": ["ResearchAndDevelopmentExpense"],
        "depreciation_amortization": ["DepreciationDepletionAndAmortization"],
    },
    "MSFT": {
        "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
        "total_liabilities": ["Liabilities"],
        "research_development": ["ResearchAndDevelopmentExpense"],
        "depreciation_amortization": [],
    },
    "GOOGL": {
        "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
        "total_liabilities": ["Liabilities"],
        "research_development": ["ResearchAndDevelopmentExpense"],
        "depreciation_amortization": [],
    },
}
