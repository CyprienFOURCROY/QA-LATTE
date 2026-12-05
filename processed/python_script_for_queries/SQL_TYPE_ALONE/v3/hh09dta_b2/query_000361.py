import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh07c'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbed_times=('vlh13', 'mean'), avg_age=('edad', 'mean'))
    n6 = n5[(n5['avg_robbed_times'] > 0) & (n5['avg_age'] < 50)].copy()
    n7 = n6.sort_values('avg_robbed_times', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8