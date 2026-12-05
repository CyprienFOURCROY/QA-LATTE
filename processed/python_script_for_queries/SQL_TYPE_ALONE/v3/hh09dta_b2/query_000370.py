import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1.0)].copy()
    n3 = tables['ii_su'].copy()
    n4 = n3[(n3['su231'] > 0.0)].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n5[n5['folio'].isin(n2['folio'])].copy()
    n7 = n6[n6['folio'].isin(n4['folio'])].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_households=('folio', 'count'))
    n9 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10