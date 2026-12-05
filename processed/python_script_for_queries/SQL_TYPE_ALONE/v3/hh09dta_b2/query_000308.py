import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20)].copy()
    n7 = n6[(n6['vlh18a'] > 0)].copy()
    n8 = n7[(n7['ls'] == '01') & (n7['edad'] > 30)].copy()
    n9 = n8[(n8['crh04_1'] == 1)].copy()
    n10 = pd.DataFrame({'avg_debt_value': [n9['crh04_2'].mean()]})

    return n10