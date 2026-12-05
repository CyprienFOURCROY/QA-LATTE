import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01') & (n1['ent'] == 20.0)].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh04'].isin([3.0]))].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_nna'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_se'].copy()
    n9 = n8[(n8['se01b'] == 1.0)].copy()
    n10 = n7[n7['folio'].isin(n9['folio'])].copy()
    n11 = pd.DataFrame({'avg_nna02': [n10['nna02'].mean()]})

    return n11