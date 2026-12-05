import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1.0)].copy()
    n3 = tables['ii_su'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_seeds_exp=('su234', 'sum'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_seeds_exp=('hh_seeds_exp', 'mean'))
    n9 = n8.sort_values('avg_hh_seeds_exp', ascending=False, kind='stable')
    n10 = n9.head(10)

    return n10