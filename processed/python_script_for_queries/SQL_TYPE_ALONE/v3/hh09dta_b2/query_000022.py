import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01e'].isin([1, 3]))].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = tables['ii_crh'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n6[n6['folio'].isin(n4['folio'])].copy()
    n9 = pd.DataFrame({'avg_debt_oax': [n8['crh04_2'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['avg_debt_oax'].item()
    n10 = n7[n7['crh04_2'] > n10_scalar].copy()
    n11 = n10[['folio', 'crh04_2', 'se01e']].copy()

    return n11