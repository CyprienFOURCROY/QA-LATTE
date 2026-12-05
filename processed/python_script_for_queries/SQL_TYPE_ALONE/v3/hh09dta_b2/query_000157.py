import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1.0)].copy()
    n6 = n3[n3['folio'].isin(n5['folio'])].copy()
    n7 = pd.DataFrame({'avg_robbery_times': [n6['vlh18a'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_robbery_times'].item()
    n8 = n6[n6['vlh18a'] > n8_scalar].copy()
    n9 = n8[['folio', 'ent', 'vlh18a']].copy()

    return n9