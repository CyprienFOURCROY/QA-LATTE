import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_elec_val=('ah04e_2', 'sum'))
    n3 = tables['ii_inr'].copy()
    n4 = n3[(n3['inr02a'] == 1.0)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = pd.DataFrame({'avg_elec_val_dairy_hh': [n5['total_elec_val'].mean()]})

    return n6