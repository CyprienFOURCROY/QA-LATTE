import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su021'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_fertilizer_expense=('su231', 'mean'))
    n6 = n5[(n5['avg_fertilizer_expense'] > 500.0)].copy()
    n7 = n6[['ent', 'avg_fertilizer_expense']].copy()

    return n7