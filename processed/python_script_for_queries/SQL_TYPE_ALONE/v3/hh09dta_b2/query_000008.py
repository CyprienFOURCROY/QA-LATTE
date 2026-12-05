import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03a'] == 1.0)].copy()
    n5 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh02_1'] == 2.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = pd.DataFrame({'avg_age_oaxaca_owners_no_debt': [n8['edad'].mean()]})

    return n9