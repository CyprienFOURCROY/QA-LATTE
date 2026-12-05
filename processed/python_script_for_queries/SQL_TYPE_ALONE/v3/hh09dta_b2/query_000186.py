import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = n4[(n4['edad'] >= 18)].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'), num_individuals=('ls', 'count'))
    n7 = n6[(n6['avg_edad'] > 35)].copy()
    n8 = n7.sort_values('avg_edad', ascending=False, kind='stable')
    n9 = n8.head(5)
    n10 = n9[['ent', 'avg_edad', 'num_individuals']].copy()

    return n10