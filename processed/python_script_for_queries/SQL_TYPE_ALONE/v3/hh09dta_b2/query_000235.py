import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah04e_1'] == 1.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_elec_val=('ah04e_2', 'sum'))
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1.0)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_vlh'].copy()
    n8 = n7[(n7['vlh18a'] > 0.0)].copy()
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = pd.DataFrame({'avg_elec_val': [n9['total_elec_val'].mean()]})

    return n10