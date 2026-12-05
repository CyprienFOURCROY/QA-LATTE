import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n2[(n2['se01c'] == 1.0)].copy()
    n5 = n1[n1['folio'].isin(n4['folio'])].copy()
    n6 = n3[(n3['nna01'] == 1.0)].copy()
    n7 = n1[n1['folio'].isin(n6['folio'])].copy()
    n8 = pd.DataFrame({'avg_age_nna': [n7['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_age_nna'].item()
    n9 = n5[n5['edad'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'ent', 'ls']].copy()

    return n10