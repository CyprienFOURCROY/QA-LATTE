import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in03c_1'] == 1)].copy()
    n5 = tables['ii_se'].copy()
    n6 = n5[(n5['se01c'] == 1)].copy()
    n7 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_hh_age=('avg_age_per_hh', 'mean'))
    n10 = n9.sort_values('state_avg_hh_age', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11