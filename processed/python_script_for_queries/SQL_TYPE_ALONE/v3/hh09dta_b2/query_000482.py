import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh04_1'] == 1.0)].copy()
    n5 = pd.DataFrame({'avg_debt': [n4['crh04_2'].mean()]})
    n6 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_debt'].item()
    n7 = n6[n6['crh04_2'] > n7_scalar].copy()
    n8 = n7[['folio', 'crh04_2']].copy()

    return n8