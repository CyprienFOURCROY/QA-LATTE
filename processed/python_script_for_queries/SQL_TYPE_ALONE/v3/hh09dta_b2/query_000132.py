import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n2.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 1)].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n5[(n5['ent'] == 20)].copy()
    n7 = pd.DataFrame({'avg_edad_oaxaca': [n6['edad'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_edad_oaxaca'].item()
    n8 = n4[n4['edad'] < n8_scalar].copy()

    return n8