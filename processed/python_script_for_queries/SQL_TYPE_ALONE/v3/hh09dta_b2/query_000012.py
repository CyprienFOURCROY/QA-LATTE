import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = n4[(n4['nna01'] == 2)].copy()
    n6 = pd.DataFrame({'avg_age_no_biz': [n5['edad'].mean()]})
    n7 = n4[(n4['nna01'] == 1)].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n8: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n8_scalar = n6['avg_age_no_biz'].item()
    n8 = n7[n7['edad'] > n8_scalar].copy()
    n9 = n8[['folio', 'edad', 'nna01']].copy()

    return n9