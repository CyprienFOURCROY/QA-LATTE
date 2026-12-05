import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh03_1'] == 1)].copy()
    n3 = pd.DataFrame({'avg_paid_amount': [n2['crh03_2'].mean()]})
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1)].copy()
    n6 = n1.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n3) != 1:
        raise ValueError('scalar_filter n7: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n7_scalar = n3['avg_paid_amount'].item()
    n7 = n6[n6['crh03_2'] > n7_scalar].copy()
    n8 = n7[['folio', 'crh03_2']].copy()

    return n8