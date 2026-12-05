import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh04_1'] == 1.0)].copy()
    n5 = pd.DataFrame({'avg_total_debt_with_debt': [n4['crh04_2'].mean()]})
    if len(n5) != 1:
        raise ValueError('scalar_filter n6: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n6_scalar = n5['avg_total_debt_with_debt'].item()
    n6 = n3[n3['crh04_2'] > n6_scalar].copy()
    n7 = n6[(n6['ent'] == 20.0) & (n6['edad'] > 30.0)].copy()
    n8 = n7[['folio', 'edad', 'ent', 'crh04_2']].copy()

    return n8