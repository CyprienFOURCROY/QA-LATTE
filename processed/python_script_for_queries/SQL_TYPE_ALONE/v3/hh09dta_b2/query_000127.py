import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_debt_business': [n4['crh04_2'].mean()]})
    n6 = tables['ii_inr'].copy()
    n7 = n6[(n6['inr02c'] == 1.0)].copy()
    n8 = n7.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n5) != 1:
        raise ValueError('scalar_filter n9: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n9_scalar = n5['avg_debt_business'].item()
    n9 = n8[n8['crh04_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'crh04_2']].copy()

    return n10