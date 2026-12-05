import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = n1[(n1['in03a'] == 3.0)].copy()
    n3 = pd.DataFrame({'avg_other_prog_no_milk': [n2['in02a10'].mean()]})
    n4 = n1[(n1['in03a'] == 1.0)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n5: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n5_scalar = n3['avg_other_prog_no_milk'].item()
    n5 = n4[n4['in02a10'] > n5_scalar].copy()
    n6 = n5[['folio', 'in02a10']].copy()
    n7 = n6.sort_values('in02a10', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8