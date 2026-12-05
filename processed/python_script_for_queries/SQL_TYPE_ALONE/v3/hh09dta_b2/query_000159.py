import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_in02a10_hh=('in02a10', 'max'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(top_hh_in02a10_per_state=('max_in02a10_hh', 'max'))
    n6 = n5.sort_values('top_hh_in02a10_per_state', ascending=False, kind='stable')
    n7 = n6.head(5)

    return n7