import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_se'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[['folio', 'edad', 'ah03d', 'ah04d_2', 'se01d']].copy()
    n7 = n6[(n6['se01d'] == 1)].copy()
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(mean_age_per_hh=('edad', 'mean'))
    n9 = pd.DataFrame({'disaster_hh_mean_age': [n8['mean_age_per_hh'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['disaster_hh_mean_age'].item()
    n10 = n8[n8['mean_age_per_hh'] > n10_scalar].copy()
    n11 = n7[n7['folio'].isin(n10['folio'])].copy()
    n12 = n11[(n11['ah03d'] == 1)].copy()
    n13 = n12[['folio', 'edad', 'ah04d_2']].copy()
    n14 = n13.sort_values('edad', ascending=False, kind='stable')
    n15 = n14.head(10)

    return n15