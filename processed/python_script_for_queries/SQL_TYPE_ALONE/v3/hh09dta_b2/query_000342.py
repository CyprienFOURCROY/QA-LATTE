import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['su01'] == 1.0)].copy()
    n5 = n4[(n4['ent'] == 20.0)].copy()
    n6 = pd.DataFrame({'avg_workers_exp_oax': [n5['su237'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_workers_exp_oax'].item()
    n7 = n5[n5['su237'] > n7_scalar].copy()
    n8 = n7[['folio', 'su237']].copy()
    n9 = n8.sort_values('su237', ascending=False, kind='stable')
    n10 = n9.head(8)

    return n10