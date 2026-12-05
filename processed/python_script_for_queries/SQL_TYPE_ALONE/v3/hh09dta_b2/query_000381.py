import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['vlh04'].isin([1.0, 2.0]))].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbery_incidents=('vlh18', 'mean'))
    n6 = n5[(n5['avg_robbery_incidents'] > 0.0)].copy()
    n7 = n6[['ent', 'avg_robbery_incidents']].copy()
    n8 = n7.sort_values('avg_robbery_incidents', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9