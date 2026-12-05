import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh08a'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = pd.DataFrame({'global_avg_age': [n2['avg_age_per_hh'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['global_avg_age'].item()
    n7 = n5[n5['avg_age_per_hh'] > n7_scalar].copy()
    n8 = pd.DataFrame({'num_hh': [n7['folio'].count()], 'mean_avg_age': [n7['avg_age_per_hh'].mean()]})

    return n8