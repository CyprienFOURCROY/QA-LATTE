import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n2[(n2['ah03d'] == 1)].copy()
    n4 = n3[['folio']].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n5[(n5['crh04_1'] == 1)].copy()
    n7 = n6[['folio']].copy()
    n8 = n1[n1['folio'].isin(n4['folio'])].copy()
    n9 = n8[n8['folio'].isin(n7['folio'])].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'))
    n11 = n10[(n10['n_households'] >= 3)].copy()
    n12 = n11.sort_values('n_households', ascending=False, kind='stable')
    n13 = n12[['ent', 'n_households']].copy()

    return n13