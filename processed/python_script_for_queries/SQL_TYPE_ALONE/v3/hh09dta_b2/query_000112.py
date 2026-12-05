import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = tables['ii_portad'].copy()
    n6 = tables['ii_in'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['in02a10'] > 0)].copy()
    n9 = pd.DataFrame({'avg_edad_prog': [n8['edad'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['avg_edad_prog'].item()
    n10 = n4[n4['edad'] > n10_scalar].copy()
    n11 = n10[['folio', 'edad', 'ent']].copy()

    return n11