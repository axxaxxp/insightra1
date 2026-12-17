"""Schema and data-quality checks for monthly insurance finance data."""
import pandas as pd
REQUIRED=["entity","reporting_period","business_line","insurance_revenue","claims_incurred","premiums","acquisition_costs","operating_expenses","technical_reserves","budget_revenue","budget_claims"]
NUMERIC=["insurance_revenue","claims_incurred","premiums","acquisition_costs","operating_expenses","technical_reserves","budget_revenue","budget_claims"]
KEY=["entity","reporting_period","business_line"]
def validate_finance_data(df: pd.DataFrame) -> list[dict[str,str]]:
    issues=[]
    missing=[c for c in REQUIRED if c not in df.columns]
    issues += [{"severity":"critical","code":"MISSING_COLUMN","message":f"Missing column: {c}"} for c in missing]
    if missing: return issues
    for c in KEY:
        if df[c].isna().any() or df[c].astype(str).str.strip().eq("").any(): issues.append({"severity":"high","code":"MISSING_KEY","message":f"Blank business key: {c}"})
    dup=df.duplicated(KEY,keep=False)
    if dup.any(): issues.append({"severity":"high","code":"DUPLICATE_KEY","message":f"{int(dup.sum())} rows have duplicate entity-period-line keys"})
    for c in NUMERIC:
        n=pd.to_numeric(df[c],errors="coerce")
        if (n.isna() & df[c].notna()).any(): issues.append({"severity":"high","code":"NON_NUMERIC","message":f"Non-numeric values in {c}"})
        if n.isna().any(): issues.append({"severity":"medium","code":"MISSING_VALUE","message":f"Missing numeric values in {c}"})
    if (~df.reporting_period.astype(str).str.match(r"^\d{4}-(0[1-9]|1[0-2])$")).any(): issues.append({"severity":"high","code":"INVALID_PERIOD","message":"Periods must use YYYY-MM"})
    return issues
