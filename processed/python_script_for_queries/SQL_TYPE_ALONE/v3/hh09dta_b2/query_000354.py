import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n2.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(household_size=('ls', 'count'))
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['in02a10'] > 0)].copy()
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(total_gov_income=('in02a10', 'sum'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_household_gov_income=('total_gov_income', 'mean'), num_qualifying_households=('total_gov_income', 'count'))
    n8 = n7.sort_values('avg_household_gov_income', ascending=False, kind='stable')

    return n8