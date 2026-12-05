import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['nna01'] == 2.0)].copy()
    n7 = pd.DataFrame({'avg_crh03_2_no_business': [n6['crh03_2'].mean()]})
    n8 = n5[(n5['nna01'] == 1.0)].copy()
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['avg_crh03_2_no_business'].item()
    n9 = n8[n8['crh03_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'nna01', 'crh03_2']].copy()

    return n10