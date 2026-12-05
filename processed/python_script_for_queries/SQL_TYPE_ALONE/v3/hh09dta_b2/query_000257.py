import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su01'] == 1)].copy()
    n3 = pd.DataFrame({'avg_chem_fert': [n2['su231'].mean()]})
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1)].copy()
    n6 = tables['ii_su'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n3) != 1:
        raise ValueError('scalar_filter n8: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n8_scalar = n3['avg_chem_fert'].item()
    n8 = n7[n7['su231'] > n8_scalar].copy()
    n9 = n8[['folio', 'nna02', 'su231']].copy()
    n10 = n9.sort_values('su231', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11