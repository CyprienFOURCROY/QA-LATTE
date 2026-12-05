import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh04'] == 3.0)].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_unsafe_age': [n4['edad'].mean()]})
    n6 = n2[(n2['vlh04'] == 2.0)].copy()
    n7 = n1.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n5) != 1:
        raise ValueError('scalar_filter n8: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n8_scalar = n5['avg_unsafe_age'].item()
    n8 = n7[n7['edad'] > n8_scalar].copy()
    n9 = n8[['folio', 'ls', 'edad']].copy()
    n10 = n9.sort_values('edad', ascending=False, kind='stable')
    n11 = n10.head(11)

    return n11