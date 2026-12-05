import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se05_1a'] == 1.0)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = tables['ii_ah'].copy()
    n7 = n6[(n6['ah04e_1'] == 1.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_electronic_val=('ah04e_2', 'mean'))
    n10 = pd.DataFrame({'global_avg': [n9['avg_electronic_val'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['global_avg'].item()
    n11 = n9[n9['avg_electronic_val'] > n11_scalar].copy()
    n12 = n11.sort_values('avg_electronic_val', ascending=False, kind='stable')
    n13 = n12[['ent', 'avg_electronic_val']].copy()

    return n13