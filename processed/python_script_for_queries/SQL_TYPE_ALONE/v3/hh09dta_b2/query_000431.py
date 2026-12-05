import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robberies=('vlh18', 'mean'), n_households=('folio', 'count'))
    n5 = n4[(n4['avg_robberies'] > 0)].copy()
    n6 = n5.sort_values('avg_robberies', ascending=False, kind='stable')
    n7 = n6.head(5)
    n8 = n7[['ent', 'avg_robberies', 'n_households']].copy()

    return n8