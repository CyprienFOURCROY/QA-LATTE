import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n2[(n2['ah03d'] == 1)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = n4[(n4['ent'] == 14)].copy()
    n6 = tables['ii_portad'].copy()
    n7 = n6[(n6['ent'] == 20)].copy()
    n8 = pd.DataFrame({'avg_age_oaxaca': [n7['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_age_oaxaca'].item()
    n9 = n5[n5['edad'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'ent']].copy()

    return n10