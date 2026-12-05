import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ah03g'] == 1.0)].copy()
    n7 = pd.DataFrame({'avg_su022_appliance': [n6['su022'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_su022_appliance'].item()
    n8 = n5[n5['su022'] > n8_scalar].copy()
    n9 = n8[(n8['vlh14'] == 1.0)].copy()
    n10 = pd.DataFrame({'count_above_avg_robbed': [n9['folio'].count()]})

    return n10