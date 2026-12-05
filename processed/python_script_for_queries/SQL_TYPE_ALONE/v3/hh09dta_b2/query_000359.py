import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su01'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_fertilizer_expense=('su231', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_fertilizer_expense=('hh_fertilizer_expense', 'mean'))

    return n6