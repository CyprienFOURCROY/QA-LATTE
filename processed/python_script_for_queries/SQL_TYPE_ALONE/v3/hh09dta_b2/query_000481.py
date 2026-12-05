import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['vlh04'].isin([3, 4]))].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(unsafe_hh_count=('folio', 'count'))
    n6 = n5[(n5['unsafe_hh_count'] >= 5)].copy()
    n7 = n6.sort_values('unsafe_hh_count', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8