import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d1'] == 1) & (n1['ah04a_2'] > 0)].copy()
    n3 = pd.DataFrame({'avg_house_val_car': [n2['ah04a_2'].mean()]})
    n4 = n1[(n1['ah03d1'] == 3) & (n1['ah04a_2'] > 0)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n5: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n5_scalar = n3['avg_house_val_car'].item()
    n5 = n4[n4['ah04a_2'] > n5_scalar].copy()
    n6 = n5[['folio', 'ah03d1', 'ah04a_2']].copy()

    return n6