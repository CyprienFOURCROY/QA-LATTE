import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20.0)].copy()
    n5 = pd.DataFrame({'avg_oaxaca_robberies': [n4['vlh18a'].mean()]})
    if len(n5) != 1:
        raise ValueError('scalar_filter n6: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n6_scalar = n5['avg_oaxaca_robberies'].item()
    n6 = n1[n1['vlh18a'] > n6_scalar].copy()
    n7 = n6[['folio', 'vlh18a']].copy()

    return n7