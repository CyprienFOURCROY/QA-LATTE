import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = tables['ii_su'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['crh01_1a'] == 1) & (n7['inr02b'] == 3) & (n7['ah04h_1'] == 1)].copy()
    n9 = tables['ii_su'].copy()
    n10 = pd.DataFrame({'avg_su022_global': [n9['su022'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['avg_su022_global'].item()
    n11 = n8[n8['su022'] > n11_scalar].copy()
    n12 = n11.sort_values('su022', ascending=False, kind='stable')
    n13 = n12[['folio', 'crh01_1a', 'inr02b', 'ah04h_1', 'su022']].copy()

    return n13