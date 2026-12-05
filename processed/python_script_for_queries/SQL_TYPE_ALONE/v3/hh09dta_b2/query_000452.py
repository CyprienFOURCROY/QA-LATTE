import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n3.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_ah'].copy()
    n6 = n5[(n5['ah03d1'] == 1)].copy()
    n7 = pd.DataFrame({'avg_motor_car_value': [n6['ah04d1_2'].mean()]})
    n8 = n4[(n4['ah03d1'] == 1)].copy()
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['avg_motor_car_value'].item()
    n9 = n8[n8['ah04d1_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'ah04d1_2', 'ent']].copy()

    return n10