import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20.0)].copy()
    n7 = n6[(n6['in02a10'] > 0.0)].copy()
    n8 = pd.DataFrame({'avg_debt_paid_gov': [n7['crh03_2'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_debt_paid_gov'].item()
    n9 = n6[n6['crh03_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'crh03_2']].copy()

    return n10