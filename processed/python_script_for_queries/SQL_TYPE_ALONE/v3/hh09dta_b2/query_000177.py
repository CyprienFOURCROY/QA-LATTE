import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 1.0)].copy()
    n5 = n4[(n4['se01b'] == 1.0)].copy()
    n6 = pd.DataFrame({'avg_shock_mv_val': [n5['ah04d_2'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_shock_mv_val'].item()
    n7 = n5[n5['ah04d_2'] < n7_scalar].copy()

    return n7