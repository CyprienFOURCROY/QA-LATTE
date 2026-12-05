import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_nna_businesses=('nna02', 'sum'))
    n4 = tables['ii_se'].copy()
    n5 = n4[['folio', 'se01e']].copy()
    n6 = n1.merge(n3, left_on='folio', right_on='folio', how='left', sort=False)
    n7 = n6.merge(n5, left_on='folio', right_on='folio', how='left', sort=False)
    n8 = n7[(n7['ah03d'] == 1.0) & (n7['ah03d1'] == 1.0)].copy()
    n9 = n8.groupby(['se01e', 'total_nna_businesses'], as_index=False, dropna=True, sort=True).agg(avg_motor_car_value=('ah04d1_2', 'mean'), hh_count=('folio', 'count'))
    n10 = n9.sort_values('avg_motor_car_value', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11