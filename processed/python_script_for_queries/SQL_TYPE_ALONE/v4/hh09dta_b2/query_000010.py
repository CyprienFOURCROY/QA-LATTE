import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['inr02e'] == 1)].copy()
    n5 = tables['ii_se'].copy()
    n6 = n5.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['se05_1a'] == 1)].copy()
    n8 = pd.DataFrame({'avg_age_borrowers': [n7['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_age_borrowers'].item()
    n9 = n4[n4['edad'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'ent', 'inr02e']].copy()
    n11 = n10.head(10)

    return n11