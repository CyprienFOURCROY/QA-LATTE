import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.rename(columns={'ls': 'ii_ah.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_motor_vehicles=('folio', 'count'), avg_car_value=('ah04d1_2', 'mean'))
    n6 = n5[(n5['n_motor_vehicles'] > 100)].copy()
    n7 = n6.sort_values('avg_car_value', ascending=False, kind='stable')
    n8 = n7[['ent', 'n_motor_vehicles', 'avg_car_value']].copy()

    return n8