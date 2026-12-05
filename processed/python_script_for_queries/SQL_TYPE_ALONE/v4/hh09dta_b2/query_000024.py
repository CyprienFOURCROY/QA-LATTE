import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent', 'ah03h', 'inr02g'], as_index=False, dropna=True, sort=True).agg(total_households=('folio', 'count'), reported_asset_values=('ah04h_2', 'count'))
    n7 = n6[(n6['total_households'] >= 5)].copy()
    n8 = n7.sort_values('reported_asset_values', ascending=False, kind='stable')
    n9 = n8.head(10)

    return n9