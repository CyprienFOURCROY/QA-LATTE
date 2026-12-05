import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20.0)].copy()
    n5 = n4[(n4['ah04a_2'] > 0)].copy()
    n6 = n5[(n5['ah03d1'] == 1.0)].copy()
    n7 = pd.DataFrame({'avg_car_owner_house_val': [n6['ah04a_2'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_car_owner_house_val'].item()
    n8 = n5[n5['ah04a_2'] > n8_scalar].copy()
    n9 = n8.sort_values('ah04a_2', ascending=False, kind='stable')
    n10 = n9.head(3)
    n11 = n10[['folio', 'ent', 'ah04a_2', 'ah03d1']].copy()

    return n11