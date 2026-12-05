import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20.0) & (n5['in02a10'] > 0.0) & (n5['crh01_1b'] == 2.0) & (n5['crh02_1'] == 1.0)].copy()
    n7 = pd.DataFrame({'avg_age_qualifying': [n6['edad'].mean()]})
    n8 = n7[['avg_age_qualifying']].copy()

    return n8