import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh03_1'] == 1.0)].copy()
    n3 = pd.DataFrame({'avg_debt_payment': [n2['crh03_2'].mean()]})
    n4 = tables['ii_su'].copy()
    n5 = n4[(n4['su01'] == 1.0)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n6: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n6_scalar = n3['avg_debt_payment'].item()
    n6 = n5[n5['su231'] > n6_scalar].copy()
    n7 = n6[['folio', 'su231']].copy()

    return n7