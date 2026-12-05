import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_elec_val=('ah04e_2', 'mean'))
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh04'].isin([1.0, 2.0]))].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_portad'].copy()
    n7 = n6.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_count=('folio', 'count'))
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(mean_elec_val_by_state=('avg_elec_val', 'mean'))
    n10 = n9.sort_values('mean_elec_val_by_state', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11