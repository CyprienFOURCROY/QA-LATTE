import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n2[(n2['nna01'] == 1.0)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n6 = n5[(n5['avg_edad'] > 35.0)].copy()
    n7 = n6[['ent', 'avg_edad']].copy()
    n8 = n7.sort_values('avg_edad', ascending=False, kind='stable')

    return n8