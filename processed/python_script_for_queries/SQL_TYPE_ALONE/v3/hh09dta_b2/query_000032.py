import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = pd.DataFrame({'avg_edad_oaxaca': [n2['edad'].mean()]})
    n4 = tables['ii_su'].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n1.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ent'] == 20) & (n7['su01'] == 1) & (n7['crh01_1b'] == 2)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n9: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n9_scalar = n3['avg_edad_oaxaca'].item()
    n9 = n8[n8['edad'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'ent', 'su01', 'crh01_1b']].copy()

    return n10