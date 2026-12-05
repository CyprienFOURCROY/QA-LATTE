import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n2.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03e'] == 1.0)].copy()
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_elec_val=('ah04e_2', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_elec_val_per_owning_hh=('hh_elec_val', 'mean'))
    n7 = n6.sort_values('avg_elec_val_per_owning_hh', ascending=False, kind='stable')
    n8 = n7.head(10)

    return n8