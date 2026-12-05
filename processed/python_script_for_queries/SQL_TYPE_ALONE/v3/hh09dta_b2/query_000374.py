import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(household_fertilizer_expense=('su231', 'sum'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_household_fertilizer_expense=('household_fertilizer_expense', 'max'))

    return n5