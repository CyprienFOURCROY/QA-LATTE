import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = pd.DataFrame({'avg_edad_global': [n1['edad'].mean()]})
    n3 = tables['ii_vlh'].copy()
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_se'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_in'].copy()
    n9 = n7.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n2) != 1:
        raise ValueError('scalar_filter n11: scalar branch n2 must return exactly one row, got ' + str(len(n2)))
    n11_scalar = n2['avg_edad_global'].item()
    n11 = n10[n10['edad'] > n11_scalar].copy()
    n12 = n11[(n11['su021'] == 1.0) & (n11['se01a'] == 1.0) & (n11['in01e_1'] == 1.0)].copy()
    n13 = n12.groupby(['vlh08c'], as_index=False, dropna=True, sort=True).agg(household_count=('folio', 'count'))

    return n13