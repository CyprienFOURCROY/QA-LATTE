import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = pd.DataFrame({'avg_robberies_high_ent': [n4['vlh18'].mean()]})
    if len(n5) != 1:
        raise ValueError('scalar_filter n6: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n6_scalar = n5['avg_robberies_high_ent'].item()
    n6 = n3[n3['vlh18'] > n6_scalar].copy()
    n7 = n6[['folio', 'ent', 'edad', 'vlh18', 'vlh04']].copy()

    return n7