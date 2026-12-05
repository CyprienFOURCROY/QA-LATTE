import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01')].copy()
    n3 = n2[(n2['ent'] == 20.0)].copy()
    n4 = pd.DataFrame({'mean_oaxaca_age': [n3['edad'].mean()]})
    n5 = tables['ii_portad'].copy()
    n6 = n5[(n5['ls'] == '01')].copy()
    n7 = tables['ii_nna'].copy()
    n8 = n7[(n7['nna01'] == 1.0)].copy()
    n9 = n6[n6['folio'].isin(n8['folio'])].copy()
    if len(n4) != 1:
        raise ValueError('scalar_filter n10: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n10_scalar = n4['mean_oaxaca_age'].item()
    n10 = n9[n9['edad'] > n10_scalar].copy()

    return n10