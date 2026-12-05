import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 3.0)].copy()
    n5 = n4[(n4['crh04_1'] == 1.0)].copy()
    n6 = pd.DataFrame({'avg_debt_non_owners': [n5['crh04_2'].mean()]})
    n7 = n3[(n3['ah03d'] == 1.0)].copy()
    n8 = n7[(n7['crh04_1'] == 1.0)].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n9: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n9_scalar = n6['avg_debt_non_owners'].item()
    n9 = n8[n8['crh04_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'ah03d', 'crh04_2']].copy()

    return n10