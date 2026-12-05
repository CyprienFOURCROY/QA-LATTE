import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = pd.DataFrame({'avg_edad': [n1['edad'].mean()]})
    n3 = tables['ii_portad'].copy()
    n4 = tables['ii_ah'].copy()
    n5 = n4[(n4['ah03d'] == 3.0)].copy()
    n6 = n3[n3['folio'].isin(n5['folio'])].copy()
    if len(n2) != 1:
        raise ValueError('scalar_filter n7: scalar branch n2 must return exactly one row, got ' + str(len(n2)))
    n7_scalar = n2['avg_edad'].item()
    n7 = n6[n6['edad'] > n7_scalar].copy()
    n8 = n7[['folio', 'ls', 'edad']].copy()
    n9 = n8.sort_values('edad', ascending=False, kind='stable')
    n10 = n9.head(8)

    return n10