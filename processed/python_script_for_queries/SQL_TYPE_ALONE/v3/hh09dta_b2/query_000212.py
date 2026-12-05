import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n2[(n2['nna01'] == 1)].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_procampo_nonag': [n4['in02a2'].mean()]})
    n6 = n5[['avg_procampo_nonag']].copy()
    n7 = n1[(n1['in02a2'] > 0)].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n8: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n8_scalar = n6['avg_procampo_nonag'].item()
    n8 = n7[n7['in02a2'] > n8_scalar].copy()
    n9 = n8[['folio', 'in02a2']].copy()

    return n9