import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_age_disaster': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    n7 = n6[(n6['ent'] == 20.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n8: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n8_scalar = n5['avg_age_disaster'].item()
    n8 = n7[n7['edad'] > n8_scalar].copy()
    n9 = n8[['folio', 'ls', 'edad', 'ent']].copy()
    n10 = n9.head(10)

    return n10