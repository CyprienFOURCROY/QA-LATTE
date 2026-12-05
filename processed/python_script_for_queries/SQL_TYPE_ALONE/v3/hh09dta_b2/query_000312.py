import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = tables['ii_inr'].copy()
    n5 = n3.rename(columns={'ls': 'ii_ah.ls'}).merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02a'] == 1) & (n5['ah03d'] == 1)].copy()
    n7 = pd.DataFrame({'avg_dairy_vehicle_value': [n6['ah04d_2'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_dairy_vehicle_value'].item()
    n8 = n2[n2['ah04d_2'] >= n8_scalar].copy()
    n9 = n8[['folio', 'ah03d', 'ah04d_2']].copy()
    n10 = n9.sort_values('ah04d_2', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11