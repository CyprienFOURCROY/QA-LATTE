import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah04e_1'] == 1.0)].copy()
    n3 = pd.DataFrame({'avg_elec_val': [n2['ah04e_2'].mean()]})
    if len(n3) != 1:
        raise ValueError('scalar_filter n4: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n4_scalar = n3['avg_elec_val'].item()
    n4 = n1[n1['ah04e_2'] > n4_scalar].copy()
    n5 = n4[['folio', 'ah04e_2']].copy()

    return n5