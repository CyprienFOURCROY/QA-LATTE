import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 0)].copy()
    n3 = n2.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_age_per_household=('edad', 'mean'))
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_of_household_averages_by_state=('avg_age_per_household', 'mean'))
    n5 = n4.sort_values('avg_of_household_averages_by_state', ascending=True, kind='stable')

    return n5