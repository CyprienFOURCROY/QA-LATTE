import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n0 = tables['ii_portad'].copy()
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d1'] == 1)].copy()
    n3 = pd.DataFrame({'avg_car_owner_house_val': [n2['ah04a_2'].mean()]})
    n4 = n1[(n1['ah03a'] == 1)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n5: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n5_scalar = n3['avg_car_owner_house_val'].item()
    n5 = n4[n4['ah04a_2'] > n5_scalar].copy()
    n6 = n5.rename(columns={'ls': 'ii_ah.ls'}).merge(n0.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[['folio', 'edad']].copy()
    n8 = n7.sort_values('edad', ascending=False, kind='stable')
    n9 = n8.head(9)

    return n9