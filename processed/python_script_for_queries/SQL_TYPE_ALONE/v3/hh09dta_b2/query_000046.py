import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh04'].isin([3, 4]))].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n5[(n5['crh02_1'] == 1)].copy()
    n7 = n4[n4['folio'].isin(n6['folio'])].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n10 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10[['ent', 'avg_age']].copy()
    n12 = n11.head(10)

    return n12