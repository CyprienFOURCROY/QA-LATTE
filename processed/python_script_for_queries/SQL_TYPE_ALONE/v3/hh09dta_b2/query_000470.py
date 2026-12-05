import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah04e_1'] == 1.0)].copy()
    n4 = tables['ii_in'].copy()
    n5 = n4[(n4['in02a10'] > 0)].copy()
    n6 = n5.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = pd.DataFrame({'num_households': [n6['folio'].count()]})

    return n7