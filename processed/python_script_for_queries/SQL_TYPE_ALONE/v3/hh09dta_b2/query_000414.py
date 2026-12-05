import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(oldest_age=('edad', 'max'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_oldest_age_by_state=('oldest_age', 'mean'))
    n7 = n6[['ent', 'avg_oldest_age_by_state']].copy()
    n8 = n7.sort_values('avg_oldest_age_by_state', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9