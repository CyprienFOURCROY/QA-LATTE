import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03e'] == 1)].copy()
    n5 = n4[['folio']].copy()
    n6 = n2[n2['folio'].isin(n5['folio'])].copy()
    n7 = tables['ii_vlh'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = tables['ii_portad'].copy()
    n10 = pd.DataFrame({'global_avg_age': [n9['edad'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['global_avg_age'].item()
    n11 = n8[n8['avg_age'] > n11_scalar].copy()
    n12 = n11[['folio', 'avg_age', 'vlh04']].copy()
    n13 = n12.sort_values('avg_age', ascending=False, kind='stable')
    n14 = n13.head(9)

    return n14