import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01e'] == 1)].copy()
    n3 = n2[(n2['se05_1b'] == 2)].copy()
    n4 = tables['ii_vlh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_se'].copy()
    n7 = n6[(n6['se01e'] == 3)].copy()
    n8 = tables['ii_vlh'].copy()
    n9 = n7.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = pd.DataFrame({'avg_arrival_ref': [n9['vlh03'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['avg_arrival_ref'].item()
    n11 = n5[n5['vlh03'] > n11_scalar].copy()
    n12 = n11[['folio', 'se01e', 'se05_1b', 'vlh03']].copy()

    return n12