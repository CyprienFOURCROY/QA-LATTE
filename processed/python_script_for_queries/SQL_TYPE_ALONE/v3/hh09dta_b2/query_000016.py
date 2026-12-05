import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1)].copy()
    n3 = tables['ii_in'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_in02a10=('in02a10', 'sum'), n_households=('folio', 'count'))
    n8 = n7[(n7['total_in02a10'] >= 10000)].copy()
    n9 = n8.sort_values('total_in02a10', ascending=False, kind='stable')
    n10 = n9[['ent', 'total_in02a10', 'n_households']].copy()

    return n10