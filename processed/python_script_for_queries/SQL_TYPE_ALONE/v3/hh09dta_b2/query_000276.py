import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'))
    n3 = n2[(n2['n_households'] >= 200)].copy()
    n4 = n3[['ent']].copy()
    n5 = n1[n1['ent'].isin(n4['ent'])].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8