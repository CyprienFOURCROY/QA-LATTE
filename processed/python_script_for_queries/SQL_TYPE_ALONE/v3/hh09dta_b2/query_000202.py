import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = pd.DataFrame({'avg_elec_val': [n4['ah04e_2'].mean()]})
    if len(n5) != 1:
        raise ValueError('scalar_filter n6: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n6_scalar = n5['avg_elec_val'].item()
    n6 = n3[n3['ah04e_2'] > n6_scalar].copy()
    n7 = n6[['folio', 'ah04e_2']].copy()

    return n7