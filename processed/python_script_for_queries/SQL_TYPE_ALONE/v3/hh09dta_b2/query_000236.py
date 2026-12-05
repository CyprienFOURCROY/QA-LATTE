import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.rename(columns={'ls': 'ii_inr.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02a'] == 1.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbery_count=('vlh18a', 'mean'), n_dairy_producers=('folio', 'count'))
    n8 = n7[(n7['n_dairy_producers'] >= 15.0)].copy()
    n9 = n8.sort_values('avg_robbery_count', ascending=False, kind='stable')
    n10 = n9.head(5)
    n11 = n10[['ent', 'n_dairy_producers', 'avg_robbery_count']].copy()

    return n11