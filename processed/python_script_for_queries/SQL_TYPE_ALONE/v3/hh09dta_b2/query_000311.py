import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n3 = n2[(n2['avg_age_per_hh'] > 35)].copy()
    n4 = tables['ii_vlh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['vlh08a'] == 1)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_hh_robbery=('folio', 'count'))
    n8 = n7[['ent', 'n_hh_robbery']].copy()
    n9 = n8.sort_values('n_hh_robbery', ascending=False, kind='stable')
    n10 = n9.head(10)

    return n10