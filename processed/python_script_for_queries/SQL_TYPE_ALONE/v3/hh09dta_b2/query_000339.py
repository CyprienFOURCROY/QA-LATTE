import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n2.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(total_elec_val=('ah04e_2', 'sum'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_elec_val=('total_elec_val', 'mean'))
    n6 = n5.sort_values('avg_hh_elec_val', ascending=False, kind='stable')
    n7 = n6.head(1)

    return n7