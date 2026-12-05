import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02c'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.rename(columns={'ls': 'ii_inr.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_meat_producers=('folio', 'count'), avg_age_producers=('edad', 'mean'))
    n6 = n5[(n5['n_meat_producers'] >= 5.0)].copy()
    n7 = n6.sort_values('avg_age_producers', ascending=False, kind='stable')
    n8 = n7[['ent', 'n_meat_producers', 'avg_age_producers']].copy()
    n9 = n8.head(5)

    return n9