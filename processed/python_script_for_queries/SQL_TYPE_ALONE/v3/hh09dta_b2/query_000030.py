import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh04_1'] == 1.0)].copy()
    n5 = n1.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = pd.DataFrame({'avg_total_debt': [n5['crh04_2'].mean()]})

    return n6