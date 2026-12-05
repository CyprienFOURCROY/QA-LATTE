import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01b'] == 1)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), count_ind=('edad', 'count'))
    n7 = n6[(n6['count_ind'] > 50)].copy()
    n8 = n7[['ent', 'avg_age', 'count_ind']].copy()
    n9 = n8.sort_values('avg_age', ascending=False, kind='stable')

    return n9