import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_in'].copy()
    n4 = n2[(n2['inr02a'] == 1.0)].copy()
    n5 = n3[n3['folio'].isin(n4['folio'])].copy()
    n6 = n5.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_total_in02a10=('in02a10', 'sum'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_in02a10=('hh_total_in02a10', 'mean'))
    n9 = n8.sort_values('avg_hh_in02a10', ascending=False, kind='stable')
    n10 = n9.head(2)

    return n10