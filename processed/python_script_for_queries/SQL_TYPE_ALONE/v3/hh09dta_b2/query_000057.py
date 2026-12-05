import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = pd.DataFrame({'avg_edad': [n1['edad'].mean()]})
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna01'] == 1.0)].copy()
    n5 = tables['ii_vlh'].copy()
    n6 = n5[(n5['vlh18a'] > 0.0)].copy()
    n7 = n4.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n2) != 1:
        raise ValueError('scalar_filter n9: scalar branch n2 must return exactly one row, got ' + str(len(n2)))
    n9_scalar = n2['avg_edad'].item()
    n9 = n8[n8['edad'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'nna01', 'vlh18a']].copy()
    n11 = n10.sort_values('edad', ascending=False, kind='stable')
    n12 = n11.head(9)

    return n12