import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1)].copy()
    n5 = n4.merge(n1, left_on='folio', right_on='folio', how='left', sort=False)
    n6 = pd.DataFrame({'avg_debt_payments': [n5['crh03_2'].mean()]})
    n8 = n6[['avg_debt_payments']].copy()

    return n8