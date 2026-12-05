import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_nna'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = n5[(n5['nna01'] == 1.0)].copy()
    n7 = pd.DataFrame({'avg_nna02': [n6['nna02'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_nna02'].item()
    n8 = n6[n6['nna02'] > n8_scalar].copy()
    n9 = n8[['folio', 'nna02']].copy()

    return n9