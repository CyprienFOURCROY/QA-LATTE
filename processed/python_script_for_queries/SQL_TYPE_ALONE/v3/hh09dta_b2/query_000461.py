import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02a'] == 1.0)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n7 = n6[(n6['avg_edad'] > 40.0)].copy()
    n8 = n7.sort_values('avg_edad', ascending=False, kind='stable')
    n9 = n8[['ent', 'avg_edad']].copy()

    return n9