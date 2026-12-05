import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['vlh04'].isin([1.0, 2.0]))].copy()
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(total_robbery_times_hh=('vlh18a', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbery_per_hh_by_state=('total_robbery_times_hh', 'mean'))
    n7 = n6.sort_values('avg_robbery_per_hh_by_state', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8