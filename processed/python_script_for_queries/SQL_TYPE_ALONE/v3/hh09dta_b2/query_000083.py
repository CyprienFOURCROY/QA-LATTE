import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in02a10'] > 0.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_se'].copy()
    n7 = n6[(n6['se01c'] == 1.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = tables['ii_ah'].copy()
    n10 = n9[(n9['ah04e_1'] == 1.0)].copy()
    n11 = n10.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_electronic_val=('ah04e_2', 'max'))
    n12 = n8.merge(n11, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = n12.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(final_val=('hh_electronic_val', 'max'))
    n14 = pd.DataFrame({'avg_electronic_device_value': [n13['final_val'].mean()], 'n_households': [n13['folio'].count()]})

    return n14