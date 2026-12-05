import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_ah'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = tables['ii_nna'].copy()
    n7 = n6[(n6['nna01'] == 1)].copy()
    n8 = n5[n5['folio'].isin(n7['folio'])].copy()
    n9 = pd.DataFrame({'avg_ah04a2_nonag': [n8['ah04a_2'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['avg_ah04a2_nonag'].item()
    n10 = n5[n5['ah04a_2'] > n10_scalar].copy()
    n11 = n10[['folio', 'ah04a_2']].copy()
    n12 = n11.sort_values('ah04a_2', ascending=False, kind='stable')
    n13 = n12.head(4)

    return n13