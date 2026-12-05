import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03d'] == 1.0)].copy()
    n5 = n1[n1['folio'].isin(n4['folio'])].copy()
    n6 = tables['ii_vlh'].copy()
    n7 = n6[(n6['vlh08a'] == 1.0)].copy()
    n8 = n5[n5['folio'].isin(n7['folio'])].copy()
    n9 = pd.DataFrame({'n_qualified_households': [n8['folio'].count()]})

    return n9