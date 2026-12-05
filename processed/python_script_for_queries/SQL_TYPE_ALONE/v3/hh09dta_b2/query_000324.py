import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh04'].isin([3, 4]))].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_size=('ls', 'count'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(num_folios=('folio', 'count'))
    n7 = n6.sort_values('num_folios', ascending=True, kind='stable')
    n8 = n7.head(5)

    return n8