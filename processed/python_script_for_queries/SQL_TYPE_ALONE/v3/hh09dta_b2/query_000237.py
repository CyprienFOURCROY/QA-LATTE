import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02a'] == 1.0)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh04_1'] == 1.0)].copy()
    n8 = pd.DataFrame({'avg_debt': [n7['crh04_2'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_debt'].item()
    n9 = n5[n5['crh04_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'crh04_2']].copy()

    return n10