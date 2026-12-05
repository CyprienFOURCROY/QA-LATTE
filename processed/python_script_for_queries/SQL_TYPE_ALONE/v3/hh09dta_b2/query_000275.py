import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh04'] != 4)].copy()
    n6 = tables['ii_nna'].copy()
    n7 = n6[(n6['nna01'] == 1)].copy()
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_businesses=('nna02', 'sum'))
    n9 = n4.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_total_businesses=('total_businesses', 'sum'), n_households=('folio', 'count'))
    n12 = n11.sort_values('n_households', ascending=False, kind='stable')

    return n12