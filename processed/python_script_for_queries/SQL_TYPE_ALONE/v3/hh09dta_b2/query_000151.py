import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_robberies=('vlh18a', 'mean'))
    n5 = n4[(n4['n_households'] >= 5)].copy()
    n6 = n5.sort_values('avg_robberies', ascending=False, kind='stable')
    n7 = n6[['ent', 'n_households', 'avg_robberies']].copy()

    return n7