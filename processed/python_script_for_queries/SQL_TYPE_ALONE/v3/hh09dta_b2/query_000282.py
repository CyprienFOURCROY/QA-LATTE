import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = pd.DataFrame({'avg_age_oax': [n2['edad'].mean()]})
    n4 = tables['ii_ah'].copy()
    n5 = n4[(n4['ah03d'] == 1)].copy()
    n6 = n2[n2['folio'].isin(n5['folio'])].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n7: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n7_scalar = n3['avg_age_oax'].item()
    n7 = n6[n6['edad'] < n7_scalar].copy()
    n8 = n7[['folio', 'ls', 'edad', 'ent']].copy()

    return n8