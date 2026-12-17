"""Read-only controls that create reviewable finance exceptions."""
import pandas as pd


EXCEPTION_COLUMNS = [
    "entity", "period", "business_line", "source_row", "control",
    "severity", "field", "actual_eur", "amount_eur", "action",
]


def detect_exceptions(df: pd.DataFrame) -> pd.DataFrame:
    """Return negative-value exceptions from monthly finance records.

    Values are read in EUR when the converted column exists; otherwise the
    original field is used. Actual-versus-budget analysis belongs in the
    dedicated budget view and is deliberately not part of this control.
    """
    if df.empty:
        return pd.DataFrame(columns=EXCEPTION_COLUMNS)

    source = df.reset_index(drop=True)
    entity_col = next((c for c in ("entity_name", "entity", "entity_id") if c in source), None)
    period_col = next((c for c in ("reporting_period_label", "reporting_period", "period_id") if c in source), None)
    line_col = next((c for c in ("business_line_name", "business_line", "business_line_id") if c in source), None)
    def context_values(column):
        if column is None:
            return pd.Series("Unknown", index=source.index, dtype="object")
        return source[column]

    context = pd.DataFrame({
        "entity": context_values(entity_col),
        "period": context_values(period_col),
        "business_line": context_values(line_col),
    })

    exceptions = []
    fields = (
        "insurance_revenue", "claims_incurred", "premiums",
        "acquisition_costs", "operating_expenses",
    )
    for field in fields:
        value_col = f"{field}_eur" if f"{field}_eur" in source.columns else field
        if value_col not in source.columns:
            continue
        values = pd.to_numeric(source[value_col], errors="coerce")
        negative_rows = values[values < 0].index
        if negative_rows.empty:
            continue
        exception_rows = context.loc[negative_rows].copy()
        exception_rows["source_row"] = negative_rows + 1
        exception_rows["control"] = "NEGATIVE_VALUE"
        exception_rows["severity"] = "high"
        exception_rows["field"] = field
        exception_rows["actual_eur"] = values.loc[negative_rows].astype(float)
        exception_rows["amount_eur"] = values.loc[negative_rows].astype(float)
        exception_rows["action"] = "Review source mapping and sign convention"
        exceptions.append(exception_rows[EXCEPTION_COLUMNS])

    if not exceptions:
        return pd.DataFrame(columns=EXCEPTION_COLUMNS)
    return pd.concat(exceptions, ignore_index=True).sort_values(
        ["source_row", "field"], kind="stable"
    ).reset_index(drop=True)
