import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1)].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n6 = n5.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_in'].copy()
    n8 = n7[(n7['in02a10'] > 0.0)].copy()
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_age=('avg_age', 'mean'), total_gov_income=('in02a10', 'sum'))
    n11 = n10.sort_values('state_avg_age', ascending=False, kind='stable')
    n12 = n11.head(5)

    return n12