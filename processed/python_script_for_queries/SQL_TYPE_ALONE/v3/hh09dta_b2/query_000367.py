import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n2[(n2['crh02_1'] == 1.0)].copy()
    n4 = pd.DataFrame({'avg_debt': [n3['crh02_2'].mean()]})
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20.0)].copy()
    if len(n4) != 1:
        raise ValueError('scalar_filter n7: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n7_scalar = n4['avg_debt'].item()
    n7 = n6[n6['crh02_2'] > n7_scalar].copy()
    n8 = n7[['folio', 'edad', 'crh02_2']].copy()

    return n8