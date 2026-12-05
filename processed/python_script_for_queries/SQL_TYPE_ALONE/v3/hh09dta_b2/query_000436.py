import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_individuals=('edad', 'count'))
    n6 = n5[(n5['avg_age'] > 45.0) & (n5['n_individuals'] >= 10)].copy()
    n7 = n6[['ent', 'avg_age', 'n_individuals']].copy()
    n8 = n7.sort_values('avg_age', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9