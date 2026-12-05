import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = tables['ii_in'].copy()
    n4 = tables['ii_nna'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ah03c'] == 1)].copy()
    n9 = pd.DataFrame({'avg_bike_owner_age': [n8['edad'].mean()]})
    n10 = n7[(n7['nna01'] == 1) & (n7['in03a'] == 1)].copy()
    if len(n9) != 1:
        raise ValueError('scalar_filter n11: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n11_scalar = n9['avg_bike_owner_age'].item()
    n11 = n10[n10['edad'] > n11_scalar].copy()
    n12 = n11[['folio', 'edad']].copy()
    n13 = n12.sort_values('edad', ascending=False, kind='stable')
    n14 = n13.head(10)

    return n14