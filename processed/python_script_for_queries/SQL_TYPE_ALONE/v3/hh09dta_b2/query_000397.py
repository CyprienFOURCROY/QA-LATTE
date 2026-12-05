import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 1)].copy()
    n5 = n3[(n3['ah03d'] == 3)].copy()
    n6 = pd.DataFrame({'avg_fert_exp_non_owners': [n5['su231'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_fert_exp_non_owners'].item()
    n7 = n4[n4['su231'] > n7_scalar].copy()
    n8 = n7[['folio', 'su231']].copy()

    return n8