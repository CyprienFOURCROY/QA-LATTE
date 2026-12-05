import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(household_other_prog_aid=('in02a10', 'sum'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_household_aid_by_state=('household_other_prog_aid', 'max'))

    return n5