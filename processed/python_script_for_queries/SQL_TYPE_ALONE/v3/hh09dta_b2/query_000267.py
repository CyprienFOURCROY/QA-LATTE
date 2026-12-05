import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n1.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n6 = pd.DataFrame({'max_bike_val_oaxaca': [n4['ah04c_2'].max()]})
    n7 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n1.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ent'] != 20)].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n10: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n10_scalar = n6['max_bike_val_oaxaca'].item()
    n10 = n8[n8['ah04c_2'] > n10_scalar].copy()
    n11 = n10.sort_values('ah04c_2', ascending=False, kind='stable')
    n12 = n11.head(10)

    return n12