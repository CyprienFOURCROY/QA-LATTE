import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio']].copy()
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in03c_1'] == 1.0)].copy()
    n5 = n4[['folio']].copy()
    n6 = tables['ii_crh'].copy()
    n7 = n6[n6['folio'].isin(n5['folio'])].copy()
    n8 = n7[n7['folio'].isin(n2['folio'])].copy()
    n9 = n8[['crh04_2']].copy()
    n10 = pd.DataFrame({'avg_household_debt': [n9['crh04_2'].mean()]})

    return n10