import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = tables['ii_vlh'].copy()
    n6 = n5[(n5['vlh18a'] > 0)].copy()
    n7 = pd.DataFrame({'avg_robs_gt0': [n6['vlh18a'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_robs_gt0'].item()
    n8 = n4[n4['vlh18a'] > n8_scalar].copy()
    n9 = n8[['folio', 'vlh18a', 'ent']].copy()
    n10 = n9.head(10)

    return n10