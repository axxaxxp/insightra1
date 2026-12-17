import pandas as pd

from finops.automation.controls import detect_exceptions


def test_detects_negative_values_using_eur_columns():
    df = pd.DataFrame({
        "entity_name": ["E1", "E2"],
        "period_id": ["2026-01", "2026-01"],
        "business_line_name": ["Motor", "Motor"],
        "insurance_revenue_eur": [-5.0, 112.0],
        "claims_incurred_eur": [20.0, -3.0],
        "premiums_eur": [10.0, 120.0],
        "acquisition_costs_eur": [2.0, 10.0],
        "operating_expenses_eur": [1.0, 5.0],
        "budget_revenue_eur": [100.0, 100.0],
    })

    result = detect_exceptions(df)

    assert len(result) == 2
    assert result["control"].tolist() == ["NEGATIVE_VALUE", "NEGATIVE_VALUE"]
    assert result["field"].tolist() == ["insurance_revenue", "claims_incurred"]
    assert result["entity"].tolist() == ["E1", "E2"]
    assert result["actual_eur"].tolist() == [-5.0, -3.0]
    assert result["source_row"].tolist() == [1, 2]


def test_returns_empty_result_when_no_negative_values_exist():
    df = pd.DataFrame({
        "insurance_revenue_eur": [100.0],
        "claims_incurred_eur": [40.0],
        "premiums_eur": [120.0],
        "acquisition_costs_eur": [10.0],
        "operating_expenses_eur": [5.0],
        "budget_revenue_eur": [1.0],
    })

    result = detect_exceptions(df)

    assert result.empty
    assert "control" in result.columns


def test_supports_local_currency_columns_and_empty_input():
    local = detect_exceptions(pd.DataFrame({"insurance_revenue": [-12.5]}))
    empty = detect_exceptions(pd.DataFrame())

    assert local.loc[0, "actual_eur"] == -12.5
    assert local.loc[0, "entity"] == "Unknown"
    assert empty.empty
