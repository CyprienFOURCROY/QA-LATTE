import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(n_individuals=('ls', 'count'))
    n3 = tables['ii_nna'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['nna01'] == 1)].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_businesses=('nna02', 'mean'), n_hh_with_business=('folio', 'count'))
    n7 = n6[(n6['avg_businesses'] >= 0)].copy()
    n8 = n7.sort_values('avg_businesses', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9