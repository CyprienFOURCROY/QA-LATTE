import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] >= 18)].copy()
    n3 = n2.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(adult_avg_age_per_hh=('edad', 'mean'))
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(highest_household_adult_avg_age=('adult_avg_age_per_hh', 'max'))
    n5 = n4.sort_values('highest_household_adult_avg_age', ascending=False, kind='stable')
    n6 = n5.head(5)

    return n6