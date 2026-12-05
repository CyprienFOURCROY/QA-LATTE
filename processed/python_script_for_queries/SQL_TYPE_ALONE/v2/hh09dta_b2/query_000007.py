import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_portad'].copy()
    n5 = n4[(n4['ent'] == 20.0)].copy()
    n6 = n5[['folio']].copy()
    n7 = n4[(n4['edad'] >= 18.0)].copy()
    n8 = n7[['folio']].copy()
    n9 = n3[n3['folio'].isin(n6['folio'])].copy()
    n10 = n9[n9['folio'].isin(n8['folio'])].copy()
    n11 = n10[(n10['nna01'] == 2.0)].copy()
    n12 = n10[(n10['nna01'] == 1.0)].copy()
    n13 = pd.DataFrame({'avg_rob_since2005_biz': [n12['vlh18a'].mean()]})
    if len(n13) != 1:
        raise ValueError('scalar_filter n14: scalar branch n13 must return exactly one row, got ' + str(len(n13)))
    n14_scalar = n13['avg_rob_since2005_biz'].item()
    n14 = n11[n11['vlh18a'] >= n14_scalar].copy()
    n15 = n14[['folio', 'vlh18a', 'nna01']].copy()
    n16 = n15.sort_values('vlh18a', ascending=False, kind='stable')
    n17 = n16.head(50)

    return n17