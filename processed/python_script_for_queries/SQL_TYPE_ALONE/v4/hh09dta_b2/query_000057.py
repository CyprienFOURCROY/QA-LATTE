import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02f'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_nna'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['nna02'] > 0)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_nna02=('nna02', 'mean'), cnt_households=('folio', 'count'))
    n9 = n8[(n8['avg_nna02'] > 1.0)].copy()
    n10 = n9[['ent', 'avg_nna02', 'cnt_households']].copy()
    n11 = n10.sort_values('avg_nna02', ascending=False, kind='stable')

    return n11