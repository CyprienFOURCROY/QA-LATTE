import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh04'].isin([3, 4]))].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_unsafe_households=('folio', 'count'), avg_age_unsafe=('edad', 'mean'))
    n6 = n5[(n5['n_unsafe_households'] >= 20)].copy()
    n7 = n6.sort_values('avg_age_unsafe', ascending=False, kind='stable')
    n8 = n7.head(5)
    n9 = n8[['ent', 'n_unsafe_households', 'avg_age_unsafe']].copy()

    return n9