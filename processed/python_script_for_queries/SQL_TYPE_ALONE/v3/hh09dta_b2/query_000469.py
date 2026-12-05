import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = n1[(n1['in02a10'] > 0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_household_age=('edad', 'mean'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_avg_hh_age_per_state=('avg_household_age', 'max'))
    n7 = n6.sort_values('max_avg_hh_age_per_state', ascending=False, kind='stable')
    n8 = n7.head(10)

    return n8