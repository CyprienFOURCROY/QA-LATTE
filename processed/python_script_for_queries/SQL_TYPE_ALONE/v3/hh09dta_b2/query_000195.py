import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'))
    n4 = tables['ii_se'].copy()
    n5 = n4[(n4['se01d'] == 1.0)].copy()
    n6 = n3[n3['folio'].isin(n5['folio'])].copy()
    n7 = tables['ii_portad'].copy()
    n8 = pd.DataFrame({'global_avg_age': [n7['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['global_avg_age'].item()
    n9 = n6[n6['avg_age_hh'] > n9_scalar].copy()
    n10 = tables['ii_ah'].copy()
    n11 = n10[(n10['ah03d'] == 1.0)].copy()
    n12 = n11.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(vehicle_owners=('ah03d', 'count'))
    n13 = n9[n9['folio'].isin(n12['folio'])].copy()
    n14 = pd.DataFrame({'qualifying_households': [n13['folio'].count()]})

    return n14