import pandas as pd
from finops.data.validation import REQUIRED,validate_finance_data
def test_missing_column_detected():
    df=pd.DataFrame(columns=[c for c in REQUIRED if c!="entity"])
    assert any(x["code"]=="MISSING_COLUMN" for x in validate_finance_data(df))
