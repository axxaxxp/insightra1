from pathlib import Path

import pandas as pd

from finops.data.relational import load_tables, validate_relational_data


def test_stochastic_portfolio_has_bidirectional_monthly_movements():
    root = Path(__file__).resolve().parents[1] / "data" / "sample" / "relational"
    tables = load_tables(root)
    assert validate_relational_data(tables) == []

    actuals = tables["actuals"].merge(
        tables["periods"][["period_id", "period_start_date"]], on="period_id"
    )
    actuals["period_start_date"] = pd.to_datetime(
        actuals["period_start_date"], format="%d.%m.%Y"
    )
    actuals = actuals.sort_values("period_start_date")
    actuals["revenue_change"] = actuals.groupby(
        ["entity_id", "business_line_id"]
    )["insurance_revenue"].pct_change()

    segment_directions = actuals.groupby(
        ["entity_id", "business_line_id"]
    )["revenue_change"].agg(
        positive=lambda values: int((values > 0).sum()),
        negative=lambda values: int((values < 0).sum()),
    )
    assert (segment_directions["positive"] > 0).all()
    assert (segment_directions["negative"] > 0).all()


def test_budget_variances_include_both_favourable_and_unfavourable_outcomes():
    root = Path(__file__).resolve().parents[1] / "data" / "sample" / "relational"
    tables = load_tables(root)
    joined = tables["actuals"].merge(
        tables["budgets"], on=["entity_id", "period_id", "business_line_id"]
    )
    variance = joined["insurance_revenue"] - joined["budget_revenue"]
    assert (variance > 0).any()
    assert (variance < 0).any()


def test_claims_ratio_and_expense_dynamics_are_not_identical():
    root = Path(__file__).resolve().parents[1] / "data" / "sample" / "relational"
    tables = load_tables(root)
    actuals = tables["actuals"].merge(
        tables["periods"][["period_id", "period_start_date"]], on="period_id"
    )
    actuals["claims_ratio"] = actuals["claims_incurred"] / actuals["insurance_revenue"]
    actuals["opex_ratio"] = actuals["operating_expenses"] / actuals["insurance_revenue"]
    corr = actuals[["claims_ratio", "opex_ratio"]].corr().iloc[0, 1]
    assert abs(corr) < 0.95
