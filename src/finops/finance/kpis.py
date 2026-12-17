"""Deterministic finance KPIs using EUR-converted values when available."""
import numpy as np
import pandas as pd

def _col(df: pd.DataFrame, name: str) -> pd.Series:
    eur_name = f"{name}_eur"
    if eur_name in df.columns:
        source = df[eur_name]
    elif name in df.columns:
        source = df[name]
    else:
        source = pd.Series(np.nan, index=df.index)
    return pd.to_numeric(source, errors="coerce")

def calculate_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    revenue = _col(out, "insurance_revenue").replace(0, np.nan)
    claims = _col(out, "claims_incurred")
    paid = _col(out, "claims_paid") if "claims_paid" in out.columns or "claims_paid_eur" in out.columns else pd.Series(np.nan, index=out.index)
    acquisition = _col(out, "acquisition_costs")
    opex = _col(out, "operating_expenses")
    premiums = _col(out, "premiums")
    reserves = _col(out, "technical_reserves")
    budget_revenue = _col(out, "budget_revenue")
    budget_claims = _col(out, "budget_claims")

    out["claims_ratio"] = claims / revenue
    out["acquisition_ratio"] = acquisition / revenue
    out["operating_expense_ratio"] = opex / revenue
    out["expense_ratio"] = (acquisition + opex) / revenue
    out["combined_ratio"] = (claims + acquisition + opex) / revenue
    out["underwriting_result"] = revenue - claims - acquisition - opex
    out["underwriting_margin"] = out["underwriting_result"] / revenue
    out["paid_to_incurred_ratio"] = paid / claims.replace(0, np.nan)
    out["reserve_to_incurred_ratio"] = reserves / claims.replace(0, np.nan)
    out["premium_to_revenue_ratio"] = premiums / revenue
    out["revenue_variance"] = _col(out, "insurance_revenue") - budget_revenue
    out["revenue_variance_pct"] = out["revenue_variance"] / budget_revenue.replace(0, np.nan)
    out["claims_variance"] = claims - budget_claims
    out["claims_variance_pct"] = out["claims_variance"] / budget_claims.replace(0, np.nan)
    out["total_expenses"] = claims + acquisition + opex
    return out

def aggregate_kpis(df: pd.DataFrame) -> dict:
    k = calculate_kpis(df)
    revenue = float(_col(k, "insurance_revenue").sum())
    claims = float(_col(k, "claims_incurred").sum())
    acquisition = float(_col(k, "acquisition_costs").sum())
    opex = float(_col(k, "operating_expenses").sum())
    premiums = float(_col(k, "premiums").sum())
    paid = float(_col(k, "claims_paid").sum())
    reserves = float(_col(k, "technical_reserves").sum())
    budget_revenue = float(_col(k, "budget_revenue").sum())
    budget_claims = float(_col(k, "budget_claims").sum())
    expenses = acquisition + opex
    return {
        "insurance_revenue": revenue,
        "premiums": premiums,
        "claims_incurred": claims,
        "claims_paid": paid,
        "claims_ratio": claims / revenue if revenue else None,
        "acquisition_ratio": acquisition / revenue if revenue else None,
        "operating_expense_ratio": opex / revenue if revenue else None,
        "expense_ratio": expenses / revenue if revenue else None,
        "combined_ratio": (claims + expenses) / revenue if revenue else None,
        "underwriting_result": revenue - claims - expenses,
        "underwriting_margin": (revenue - claims - expenses) / revenue if revenue else None,
        "paid_to_incurred_ratio": paid / claims if claims else None,
        "reserve_to_incurred_ratio": reserves / claims if claims else None,
        "premium_to_revenue_ratio": premiums / revenue if revenue else None,
        "revenue_variance": revenue - budget_revenue,
        "revenue_variance_pct": (revenue - budget_revenue) / budget_revenue if budget_revenue else None,
        "claims_variance": claims - budget_claims,
        "claims_variance_pct": (claims - budget_claims) / budget_claims if budget_claims else None,
    }
