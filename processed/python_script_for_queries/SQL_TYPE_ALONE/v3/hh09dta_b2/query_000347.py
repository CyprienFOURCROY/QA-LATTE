import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03a'] == 1)].copy()
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in02a10'] > 0)].copy()
    n5 = n4[['folio']].copy()
    n6 = n2[n2['folio'].isin(n5['folio'])].copy()
    n7 = pd.DataFrame({'avg_val_gov_hh': [n6['ah04a_2'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_val_gov_hh'].item()
    n8 = n2[n2['ah04a_2'] > n8_scalar].copy()
    n9 = tables['ii_portad'].copy()
    n10 = n9[['folio', 'ent']].copy()
    n11 = n8.merge(n10, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11[['folio', 'ent', 'ah04a_2']].copy()

    return n12