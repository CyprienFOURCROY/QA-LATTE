import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh03_1'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_individuals=('ls', 'count'), avg_age=('edad', 'mean'))
    n6 = n5[(n5['n_individuals'] >= 5)].copy()
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n8 = n7.head(5)
    n9 = n8[['ent', 'n_individuals', 'avg_age']].copy()

    return n9