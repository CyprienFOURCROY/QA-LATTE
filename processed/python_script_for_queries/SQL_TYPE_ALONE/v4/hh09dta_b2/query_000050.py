import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d1'] == 1.0) & (n3['crh02_1'] == 1.0)].copy()
    n5 = pd.DataFrame({'avg_debt_car_owners': [n4['crh02_2'].mean()]})
    n6 = n3[(n3['ah03b'] == 1.0) & (n3['crh02_1'] == 1.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_debt_car_owners'].item()
    n7 = n6[n6['crh02_2'] > n7_scalar].copy()
    n8 = n7[(n7['ah04b_2'] > 0.0)].copy()
    n9 = n8[['folio', 'crh02_2', 'ah04b_2']].copy()

    return n9