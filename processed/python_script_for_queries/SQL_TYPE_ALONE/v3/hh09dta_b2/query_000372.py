import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['su01'] == 1) & (n3['se01d'] == 1) & (n3['su237'] > 0)].copy()
    n5 = pd.DataFrame({'avg_exp_workers_disaster': [n4['su237'].mean()]})
    n6 = n3[(n3['su01'] == 1) & (n3['su237'] > 0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_exp_workers_disaster'].item()
    n7 = n6[n6['su237'] > n7_scalar].copy()
    n8 = n7[['folio', 'su237', 'se01d']].copy()
    n9 = n8.sort_values('su237', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10