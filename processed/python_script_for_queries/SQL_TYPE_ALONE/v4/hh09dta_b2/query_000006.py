import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = tables['ii_se'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['se01c'] == 1)].copy()
    n9 = pd.DataFrame({'avg_age_unemp': [n8['edad'].mean()]})
    n10 = n7[(n7['se01c'] == 3) & (n7['su01'] == 1) & (n7['ah03g'] == 1)].copy()
    if len(n9) != 1:
        raise ValueError('scalar_filter n11: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n11_scalar = n9['avg_age_unemp'].item()
    n11 = n10[n10['edad'] > n11_scalar].copy()
    n12 = n11[['folio', 'edad', 'su01', 'ah03g', 'se01c']].copy()
    n13 = n12.sort_values('edad', ascending=False, kind='stable')
    n14 = n13.head(10)

    return n14