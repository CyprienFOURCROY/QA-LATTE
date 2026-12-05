import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh13'] > 0)].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_violations=('vlh13', 'sum'))
    n5 = n1.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_violations=('n_violations', 'mean'))
    n7 = n6.sort_values('avg_violations', ascending=False, kind='stable')
    n8 = n7.head(3)

    return n8