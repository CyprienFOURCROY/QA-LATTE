import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 1.0)].copy()
    n5 = pd.DataFrame({'global_avg_age_vehicle_owners': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    n7 = tables['ii_ah'].copy()
    n8 = n6.rename(columns={'ls': 'ii_portad.ls'}).merge(n7.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['ah03a'] == 1.0)].copy()
    n10 = n9.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_avg_age=('edad', 'mean'))
    if len(n5) != 1:
        raise ValueError('scalar_filter n11: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n11_scalar = n5['global_avg_age_vehicle_owners'].item()
    n11 = n10[n10['hh_avg_age'] > n11_scalar].copy()
    n12 = n11[['folio', 'hh_avg_age']].copy()
    n13 = n12.sort_values('hh_avg_age', ascending=False, kind='stable')
    n14 = n13.head(10)

    return n14