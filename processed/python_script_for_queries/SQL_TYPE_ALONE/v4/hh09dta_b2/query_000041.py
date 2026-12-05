import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = tables['ii_nna'].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['vlh01a'] == 1)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_bicycle_val=('ah04c_2', 'mean'), avg_nna_count=('nna02', 'mean'))
    n10 = n9[(n9['avg_nna_count'] > 1.0)].copy()
    n11 = n10[['ent', 'avg_bicycle_val', 'avg_nna_count']].copy()

    return n11