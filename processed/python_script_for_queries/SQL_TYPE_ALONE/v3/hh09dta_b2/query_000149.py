import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['vlh04'].isin([3, 4]))].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), max_robberies_unsafe=('vlh18', 'max'))
    n6 = n5.sort_values('n_households', ascending=False, kind='stable')
    n7 = n6.head(5)

    return n7