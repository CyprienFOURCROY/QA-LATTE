import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02a'] == 1) & (n5['su01'] == 1)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_farming_dairy_hh=('edad', 'mean'), n_individuals=('folio', 'count'))
    n8 = n7[(n7['n_individuals'] > 0)].copy()
    n9 = n8.sort_values('avg_age_farming_dairy_hh', ascending=False, kind='stable')

    return n9