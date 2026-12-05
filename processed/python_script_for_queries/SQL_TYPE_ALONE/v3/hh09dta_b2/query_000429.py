import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh08a'] == 1.0)].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_size=('edad', 'count'), hh_safety=('vlh04', 'count'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(num_households=('folio', 'count'), total_safety=('hh_safety', 'sum'))
    n7 = n6[['ent', 'num_households', 'total_safety']].copy()
    n8 = n7.sort_values('num_households', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9