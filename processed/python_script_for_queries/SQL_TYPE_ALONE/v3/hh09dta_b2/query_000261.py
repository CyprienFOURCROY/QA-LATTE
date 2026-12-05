import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['crh02_1'] == 1.0) & (n5['vlh04'].isin([3.0, 4.0]))].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'), n_observaciones=('folio', 'count'))
    n8 = n7[(n7['avg_edad'] > 45.0)].copy()
    n9 = n8.sort_values('avg_edad', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10