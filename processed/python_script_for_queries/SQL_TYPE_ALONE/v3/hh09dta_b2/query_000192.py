import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01')].copy()
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se01b'] == 1.0)].copy()
    n5 = tables['ii_su'].copy()
    n6 = n5[(n5['su021'] == 3.0)].copy()
    n7 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = pd.DataFrame({'avg_age_ref': [n8['edad'].mean()]})
    n10 = n5[(n5['su021'] == 1.0)].copy()
    n11 = n10.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n9) != 1:
        raise ValueError('scalar_filter n13: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n13_scalar = n9['avg_age_ref'].item()
    n13 = n12[n12['edad'] >= n13_scalar].copy()
    n14 = n13[['folio', 'edad', 'ent']].copy()

    return n14