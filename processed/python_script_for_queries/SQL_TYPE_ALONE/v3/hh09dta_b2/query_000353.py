import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_se'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['nna01'] == 1) & (n5['se01d'] == 1)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_households=('folio', 'count'))
    n8 = n7[(n7['n_households'] >= 5)].copy()
    n9 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10