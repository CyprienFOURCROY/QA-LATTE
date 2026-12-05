import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n2[(n2['vlh04'] == 1.0)].copy()
    n5 = n3[(n3['nna01'] == 1.0)].copy()
    n6 = n4[n4['folio'].isin(n5['folio'])].copy()
    n7 = n1.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_size=('ls', 'count'))
    n9 = pd.DataFrame({'avg_hh_size': [n8['hh_size'].mean()]})

    return n9