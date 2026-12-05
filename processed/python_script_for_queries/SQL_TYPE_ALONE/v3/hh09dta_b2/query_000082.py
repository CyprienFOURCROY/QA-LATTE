import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['nna01'] == 2.0)].copy()
    n5 = pd.DataFrame({'avg_age_no_biz': [n4['edad'].mean()]})
    n6 = n3[(n3['nna01'] == 1.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_age_no_biz'].item()
    n7 = n6[n6['edad'] > n7_scalar].copy()
    n8 = n7[['folio', 'edad', 'nna01']].copy()

    return n8