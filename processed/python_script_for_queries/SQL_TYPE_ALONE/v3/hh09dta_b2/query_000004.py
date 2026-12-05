import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02a'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(hh_size=('folio', 'count'))
    n6 = n5[['ent', 'hh_size']].copy()
    n7 = n6.sort_values('hh_size', ascending=False, kind='stable')
    n8 = n7.head(1)

    return n8