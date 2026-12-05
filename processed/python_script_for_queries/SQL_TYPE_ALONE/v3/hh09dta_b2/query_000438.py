import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(mean_edad_by_state=('edad', 'mean'))
    n7 = n5.merge(n6, left_on='ent', right_on='ent', how='left', sort=False)
    n8 = n7[(n7['ent'] == 20) & (n7['vlh04'].isin([3, 4])) & (n7['su01'] == 1)].copy()
    n9 = n8.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_land_use=('su01', 'count'))
    n10 = n9.groupby(['hh_land_use'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'))
    n11 = n10.sort_values('hh_land_use', ascending=True, kind='stable')
    n12 = n11.head(10)

    return n12