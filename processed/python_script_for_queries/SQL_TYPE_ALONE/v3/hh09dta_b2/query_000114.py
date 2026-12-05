import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_members=('edad', 'count'))
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in02a10'] > 0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_total_income=('in02a10', 'sum'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_income=('hh_total_income', 'mean'))
    n8 = n7.sort_values('avg_hh_income', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9