import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n2[(n2['in02a10'] > 0)].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh02_2'] > 0)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n1.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ent'] == 20)].copy()
    n9 = n8.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(mean_age=('edad', 'mean'))
    n10 = n9.sort_values('mean_age', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11