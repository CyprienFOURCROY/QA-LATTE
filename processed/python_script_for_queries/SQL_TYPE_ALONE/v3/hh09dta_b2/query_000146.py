import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh04'].isin([1, 2]))].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_age=('edad', 'mean'))
    n6 = n5[(n5['n_households'] >= 3)].copy()
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n8 = n7.head(5)
    n9 = n8[['ent', 'n_households', 'avg_age']].copy()

    return n9