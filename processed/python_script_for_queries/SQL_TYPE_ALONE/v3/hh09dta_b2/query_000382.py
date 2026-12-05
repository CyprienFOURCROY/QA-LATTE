import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = pd.DataFrame({'global_avg_edad': [n2['edad'].mean()]})
    if len(n3) != 1:
        raise ValueError('scalar_filter n4: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n4_scalar = n3['global_avg_edad'].item()
    n4 = n1[n1['edad'] > n4_scalar].copy()
    n5 = tables['ii_in'].copy()
    n6 = n5[(n5['in02a10'] > 0)].copy()
    n7 = n4[n4['folio'].isin(n6['folio'])].copy()
    n8 = n7.sort_values('edad', ascending=False, kind='stable')
    n9 = n8.head(3)

    return n9