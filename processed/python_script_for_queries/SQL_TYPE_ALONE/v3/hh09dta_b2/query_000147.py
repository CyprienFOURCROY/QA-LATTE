import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh18'] > 0)].copy()
    n3 = pd.DataFrame({'avg_robbery_count': [n2['vlh18'].mean()]})
    n4 = tables['ii_vlh'].copy()
    n5 = n4[(n4['vlh12a'] == 1)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n6: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n6_scalar = n3['avg_robbery_count'].item()
    n6 = n5[n5['vlh18'] > n6_scalar].copy()
    n7 = tables['ii_portad'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[['folio', 'vlh12a', 'vlh18', 'ent', 'edad']].copy()
    n10 = n9.sort_values('vlh18', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11