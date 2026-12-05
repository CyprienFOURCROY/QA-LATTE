import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = pd.DataFrame({'avg_age_disaster': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_age_disaster'].item()
    n7 = n6[n6['edad'] > n7_scalar].copy()
    n8 = tables['ii_se'].copy()
    n9 = n8[(n8['se01e'] == 1)].copy()
    n10 = n7.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10[['folio', 'edad', 'ent', 'se01e', 'se05_1b']].copy()

    return n11