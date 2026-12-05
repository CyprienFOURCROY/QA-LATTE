import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_se'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['se01b'] == 1) & (n5['inr02h'] == 1)].copy()
    n7 = pd.DataFrame({'avg_age_qualifying': [n6['edad'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_age_qualifying'].item()
    n8 = n5[n5['edad'] > n8_scalar].copy()
    n9 = n8[['folio', 'edad', 'ent', 'se01b', 'inr02h']].copy()
    n10 = n9.head(100)

    return n10