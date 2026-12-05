import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 1.0) & (n3['in02a10'] > 0.0)].copy()
    n5 = pd.DataFrame({'avg_payment_vehicle_owners': [n4['in02a10'].mean()]})
    n6 = n3[(n3['ah03d'] != 1.0) & (n3['in02a10'] > 0.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_payment_vehicle_owners'].item()
    n7 = n6[n6['in02a10'] > n7_scalar].copy()
    n8 = n7[['folio', 'in02a10', 'ah03d']].copy()
    n9 = n8.sort_values('in02a10', ascending=False, kind='stable')
    n10 = n9.head(50)

    return n10