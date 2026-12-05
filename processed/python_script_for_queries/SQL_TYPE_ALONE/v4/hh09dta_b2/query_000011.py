import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_in'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['crh02_1'] == 1)].copy()
    n7 = pd.DataFrame({'avg_nna02': [n6['nna02'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_nna02'].item()
    n8 = n6[n6['nna02'] > n8_scalar].copy()
    n9 = n8[['folio', 'crh02_1', 'nna02', 'in03c_1']].copy()
    n10 = n9.sort_values('nna02', ascending=False, kind='stable')
    n11 = n10.head(2)

    return n11