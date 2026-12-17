import pandas as pd
import pytest
from finops.finance.kpis import calculate_kpis
def test_kpis():
    df=pd.DataFrame({"insurance_revenue":[100.],"claims_incurred":[60.],"acquisition_costs":[10.],"operating_expenses":[5.],"budget_revenue":[90.],"budget_claims":[55.]})
    out=calculate_kpis(df)
    assert out.loc[0,"claims_ratio"]==pytest.approx(.60)
    assert out.loc[0,"combined_ratio"]==pytest.approx(.75)
    assert out.loc[0,"revenue_variance"]==pytest.approx(10.)
