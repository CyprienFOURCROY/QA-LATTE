import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah04e_1'] == 1)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(max_elec_val=('ah04e_2', 'max'))
    n4 = pd.DataFrame({'avg_max_elec_val': [n3['max_elec_val'].mean()]})
    n5 = tables['ii_ah'].copy()
    n6 = n5[(n5['ah04e_1'] == 1)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_elec_val=('ah04e_2', 'max'))
    if len(n4) != 1:
        raise ValueError('scalar_filter n8: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n8_scalar = n4['avg_max_elec_val'].item()
    n8 = n7[n7['hh_elec_val'] > n8_scalar].copy()
    n9 = tables['ii_nna'].copy()
    n10 = n8.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10[(n10['nna01'] == 1)].copy()
    n12 = n11[['folio', 'hh_elec_val', 'nna01']].copy()
    n13 = n12.sort_values('hh_elec_val', ascending=False, kind='stable')
    n14 = n13.head(8)

    return n14