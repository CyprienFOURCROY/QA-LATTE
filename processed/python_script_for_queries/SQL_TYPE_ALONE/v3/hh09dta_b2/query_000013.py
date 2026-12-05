import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_nna'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['se01d'] == 1)].copy()
    n7 = pd.DataFrame({'avg_edad_oax_disaster': [n6['edad'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_edad_oax_disaster'].item()
    n8 = n6[n6['edad'] > n8_scalar].copy()
    n9 = n8[['folio', 'edad', 'se01d', 'nna01']].copy()

    return n9