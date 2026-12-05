import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh03_2'] >= 5000)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_individuals=('edad', 'count'), avg_age=('edad', 'mean'))
    n6 = n5[(n5['n_individuals'] >= 5)].copy()
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n8 = n7[['ent', 'n_individuals', 'avg_age']].copy()

    return n8