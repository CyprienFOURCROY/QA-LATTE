import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n2[(n2['ah03d'] == 1.0)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_age=('edad', 'mean'))
    n6 = n5[(n5['n_households'] >= 3)].copy()
    n7 = n6[(n6['avg_age'] > 40.0)].copy()
    n8 = n7.sort_values('avg_age', ascending=False, kind='stable')
    n9 = n8[['ent', 'n_households', 'avg_age']].copy()
    n10 = n9.head(5)

    return n10