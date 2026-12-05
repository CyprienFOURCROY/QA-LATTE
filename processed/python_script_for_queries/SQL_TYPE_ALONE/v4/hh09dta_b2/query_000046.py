import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su01'] == 1.0)].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna02'] >= 1.0)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = tables['ii_ah'].copy()
    n7 = n6[(n6['ah04d1_1'] == 1.0)].copy()
    n8 = n5[n5['folio'].isin(n7['folio'])].copy()
    n9 = tables['ii_crh'].copy()
    n10 = n8.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10[(n10['crh04_1'] == 1.0)].copy()
    n12 = pd.DataFrame({'avg_debt': [n11['crh04_2'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['avg_debt'].item()
    n13 = n11[n11['crh04_2'] > n13_scalar].copy()
    n14 = n13[['folio', 'crh04_2']].copy()
    n15 = n14.head(10)

    return n15