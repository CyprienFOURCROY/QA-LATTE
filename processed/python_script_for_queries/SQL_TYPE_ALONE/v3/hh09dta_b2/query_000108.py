import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 3)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.rename(columns={'ls': 'ii_ah.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_age_no_vehicle': [n4['edad'].mean()]})
    n6 = tables['ii_crh'].copy()
    n7 = n6.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.rename(columns={'ls': 'ii_ah.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['ah03d'] == 1) & (n8['crh02_1'] == 1)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n10: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n10_scalar = n5['avg_age_no_vehicle'].item()
    n10 = n9[n9['edad'] > n10_scalar].copy()
    n11 = pd.DataFrame({'n_older_vehicle_owners_with_debt': [n10['folio'].count()]})

    return n11