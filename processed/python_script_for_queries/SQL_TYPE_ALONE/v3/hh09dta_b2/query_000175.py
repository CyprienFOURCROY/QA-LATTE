import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 50.0)].copy()
    n3 = tables['ii_in'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = pd.DataFrame({'total_other_gov_amount': [n4['in02a10'].sum()]})

    return n5