import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_se'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['se01d'] == 1.0)].copy()
    n8 = n7[(n7['crh02_1'] == 1.0)].copy()
    n9 = pd.DataFrame({'avg_debt_among_debtors': [n8['crh02_2'].mean()], 'n_debt_hh': [n8['folio'].count()]})

    return n9