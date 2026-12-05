import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su231'] > 0)].copy()
    n3 = pd.DataFrame({'avg_fert_expense': [n2['su231'].mean()]})
    n4 = tables['ii_su'].copy()
    n5 = n4[(n4['su231'] > 0)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n6: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n6_scalar = n3['avg_fert_expense'].item()
    n6 = n5[n5['su231'] > n6_scalar].copy()
    n7 = tables['ii_se'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[['folio', 'su231', 'se05_1a']].copy()

    return n9