import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(mean_age=('edad', 'mean'))
    n3 = tables['ii_ah'].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_elec_val=('ah04e_2', 'sum'))
    n5 = tables['ii_inr'].copy()
    n6 = n5.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_dairy_qty=('inr03a', 'sum'))
    n7 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = tables['ii_nna'].copy()
    n10 = n9[(n9['nna01'] == 1.0)].copy()
    n11 = n8.merge(n10, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11[['folio', 'mean_age', 'total_elec_val', 'total_dairy_qty', 'nna02']].copy()

    return n12