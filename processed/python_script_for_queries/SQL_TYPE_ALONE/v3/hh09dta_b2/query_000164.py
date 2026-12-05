import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_elec_val=('ah04e_2', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_elec_val=('hh_elec_val', 'mean'))
    n7 = n6.sort_values('avg_hh_elec_val', ascending=False, kind='stable')

    return n7