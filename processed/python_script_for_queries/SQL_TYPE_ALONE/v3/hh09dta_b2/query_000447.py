import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su01'] == 3.0)].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = pd.DataFrame({'avg_rob_nonfarm': [n4['vlh18a'].mean()]})
    n6 = tables['ii_vlh'].copy()
    n7 = n6[(n6['vlh18a'] > 0)].copy()
    n8 = tables['ii_su'].copy()
    n9 = n8[(n8['su01'] == 1.0)].copy()
    n10 = n7[n7['folio'].isin(n9['folio'])].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n11: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n11_scalar = n5['avg_rob_nonfarm'].item()
    n11 = n10[n10['vlh18a'] > n11_scalar].copy()
    n12 = n11.sort_values('vlh18a', ascending=False, kind='stable')
    n13 = n12[['folio', 'vlh18a']].copy()

    return n13