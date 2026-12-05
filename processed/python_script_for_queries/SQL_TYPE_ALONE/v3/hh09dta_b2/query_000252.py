import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1)].copy()
    n3 = pd.DataFrame({'avg_debt_val': [n2['crh02_2'].mean()]})
    n4 = tables['ii_portad'].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['ent'] == 20) & (n6['crh02_1'] == 1)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n8: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n8_scalar = n3['avg_debt_val'].item()
    n8 = n7[n7['crh02_2'] > n8_scalar].copy()
    n9 = n8[['folio', 'ent', 'crh02_2']].copy()

    return n9