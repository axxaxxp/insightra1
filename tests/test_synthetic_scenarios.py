from pathlib import Path

import pandas as pd

from finops.data.relational import build_finance_model, load_tables, validate_relational_data
from finops.finance.kpis import calculate_kpis


def test_portfolio_has_multiyear_growth_and_differentiated_claims_trends():
    root = Path(__file__).resolve().parents[1] / "data" / "sample" / "relational"
    tables = load_tables(root)
    assert validate_relational_data(tables) == []
    model = calculate_kpis(build_finance_model(tables))
    model["year"] = pd.to_datetime(model["period_start_date"]).dt.year
    annual = model.groupby(["entity_id", "year"], as_index=False).agg(
        revenue_per_month=("insurance_revenue_eur", "mean"),
        claims_ratio=("claims_ratio", "mean"),
        opex_ratio=("operating_expense_ratio", "mean"),
    )
    for entity_id in tables["entities"]["entity_id"]:
        first = annual.loc[(annual.entity_id == entity_id) & (annual.year == 2022), "revenue_per_month"].iloc[0]
        last = annual.loc[(annual.entity_id == entity_id) & (annual.year == 2026), "revenue_per_month"].iloc[0]
        assert last > first * 1.08
    uk_2022 = annual.loc[(annual.entity_id == "UK_INS") & (annual.year == 2022), "claims_ratio"].iloc[0]
    uk_2026 = annual.loc[(annual.entity_id == "UK_INS") & (annual.year == 2026), "claims_ratio"].iloc[0]
    assert uk_2026 > uk_2022
    de_2022 = annual.loc[(annual.entity_id == "DE_INS") & (annual.year == 2022), "opex_ratio"].iloc[0]
    de_2026 = annual.loc[(annual.entity_id == "DE_INS") & (annual.year == 2026), "opex_ratio"].iloc[0]
    assert de_2026 < de_2022


def test_us_property_catastrophe_shock_is_visible_in_claims_ratio():
    root = Path(__file__).resolve().parents[1] / "data" / "sample" / "relational"
    tables = load_tables(root)
    model = calculate_kpis(build_finance_model(tables))
    sample = model.loc[(model.entity_id == "US_RE") & (model.business_line_id == "PROP")].copy()
    sample["month"] = pd.to_datetime(sample["period_start_date"]).dt.month
    sample["year"] = pd.to_datetime(sample["period_start_date"]).dt.year
    event = sample.loc[(sample.year == 2024) & (sample.month == 9), "claims_ratio"].iloc[0]
    baseline = sample.loc[(sample.year == 2024) & (~sample.month.isin([9, 10, 11])), "claims_ratio"].mean()
    assert event > baseline + .10
