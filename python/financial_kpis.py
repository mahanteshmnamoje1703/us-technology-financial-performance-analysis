"""Reusable KPI calculations. EBITDA remains a proxy; Alphabet is excluded because the available D&A is depreciation-only."""
import pandas as pd

def add_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy().sort_values(["ticker", "fiscal_year"]).copy()
    out["revenue_growth_pct"] = out.groupby("ticker")["revenue"].pct_change() * 100
    out["net_profit_margin_pct"] = out["net_income"] / out["revenue"] * 100
    out["operating_margin_pct"] = out["operating_income"] / out["revenue"] * 100
    out["free_cash_flow"] = out["operating_cash_flow"] - out["capex"].abs()
    out["ebitda_proxy"] = out["operating_income"] + out["depreciation_amortization"]
    out.loc[out["ticker"].eq("GOOGL"), "ebitda_proxy"] = pd.NA
    out["ebitda_margin_proxy_pct"] = out["ebitda_proxy"] / out["revenue"] * 100
    prior_assets = out.groupby("ticker")["total_assets"].shift(1)
    out["average_assets"] = (out["total_assets"] + prior_assets) / 2
    out.loc[prior_assets.isna(), "average_assets"] = pd.NA
    out["asset_growth_pct"] = out.groupby("ticker")["total_assets"].pct_change(fill_method=None) * 100
    out["return_on_assets_pct"] = out["net_income"] / out["average_assets"] * 100
    return out
