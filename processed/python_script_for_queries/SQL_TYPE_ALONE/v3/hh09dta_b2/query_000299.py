import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh12c'] == 3.0)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households_per_state=('folio', 'count'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_households_per_state=('n_households_per_state', 'max'))
    n7 = n6.sort_values('max_households_per_state', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8