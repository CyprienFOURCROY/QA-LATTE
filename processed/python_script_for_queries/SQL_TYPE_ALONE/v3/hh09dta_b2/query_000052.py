import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh04_1'] == 1.0)].copy()
    n5 = n4[(n4['nna01'] == 2.0)].copy()
    n6 = pd.DataFrame({'avg_debt_no_biz': [n5['crh04_2'].mean()]})
    n7 = n4[(n4['nna01'] == 1.0)].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n8: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n8_scalar = n6['avg_debt_no_biz'].item()
    n8 = n7[n7['crh04_2'] > n8_scalar].copy()
    n9 = n8[['folio', 'crh04_2', 'nna01']].copy()

    return n9