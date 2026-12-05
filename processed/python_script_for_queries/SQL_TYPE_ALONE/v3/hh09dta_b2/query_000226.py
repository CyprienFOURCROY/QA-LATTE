import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['in03a'] == 1.0) & (n5['nna01'] == 1.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_nna02=('nna02', 'mean'), hh_count=('folio', 'count'))
    n8 = n7[(n7['avg_nna02'] > 0.5)].copy()
    n9 = n8[['ent', 'avg_nna02', 'hh_count']].copy()
    n10 = n9.sort_values('avg_nna02', ascending=False, kind='stable')
    n11 = n10.head(2)

    return n11