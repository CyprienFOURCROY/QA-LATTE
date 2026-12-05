import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = tables['ii_in'].copy()
    n3 = pd.DataFrame({'avg_in02a10': [n2['in02a10'].mean()]})
    if len(n3) != 1:
        raise ValueError('scalar_filter n4: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n4_scalar = n3['avg_in02a10'].item()
    n4 = n1[n1['in02a10'] > n4_scalar].copy()
    n5 = tables['ii_vlh'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='left', sort=False)
    n7 = n6[(n6['vlh04'] == 3)].copy()
    n8 = n7[['folio', 'in02a10', 'vlh04']].copy()

    return n8