import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[(n3['rel'] == 20.0)].copy()
    n5 = n4.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_individuals=('ls', 'count'))
    n7 = n6[(n6['n_individuals'] >= 20)].copy()
    n8 = n7.sort_values('avg_age', ascending=False, kind='stable')
    n9 = n8.head(5)
    n10 = n9[['ent', 'avg_age', 'n_individuals']].copy()

    return n10