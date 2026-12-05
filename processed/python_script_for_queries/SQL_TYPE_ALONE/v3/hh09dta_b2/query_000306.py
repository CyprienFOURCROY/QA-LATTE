import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['in03a'] == 1)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'), cnt_hh=('folio', 'count'))
    n6 = n5[(n5['avg_edad'] > 35)].copy()
    n7 = n6.sort_values('avg_edad', ascending=False, kind='stable')
    n8 = n7[['ent', 'avg_edad', 'cnt_hh']].copy()
    n9 = n8.head(5)

    return n9