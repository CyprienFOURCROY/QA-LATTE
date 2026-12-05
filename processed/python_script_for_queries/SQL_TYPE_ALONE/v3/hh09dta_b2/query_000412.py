import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03e'] == 1.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(max_elec_val=('ah04e_2', 'max'))
    n8 = pd.DataFrame({'avg_oax_elec_val': [n3['max_elec_val'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_oax_elec_val'].item()
    n9 = n3[n3['max_elec_val'] > n9_scalar].copy()
    n10 = n9.sort_values('max_elec_val', ascending=False, kind='stable')
    n11 = n10.head(10)
    n12 = n11[['folio', 'max_elec_val']].copy()

    return n12