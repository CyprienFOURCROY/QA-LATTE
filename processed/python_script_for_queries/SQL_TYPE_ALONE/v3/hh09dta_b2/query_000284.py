import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['nna01'] == 1.0)].copy()
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_business_count=('nna02', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_businesses_per_hh=('hh_business_count', 'mean'))
    n7 = n6.sort_values('avg_businesses_per_hh', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8