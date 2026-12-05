import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh01_1b'] == 2.0) & (n3['edad'] > 35.0)].copy()
    n5 = n1[(n1['crh03_1'] == 1.0)].copy()
    n6 = pd.DataFrame({'avg_debt_payment': [n5['crh03_2'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_debt_payment'].item()
    n7 = n4[n4['crh03_2'] < n7_scalar].copy()
    n8 = n7[['folio', 'edad', 'ent', 'crh03_2']].copy()

    return n8