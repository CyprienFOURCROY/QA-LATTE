import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ii_ah.ls'] == 1)].copy()
    n5 = tables['ii_in'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[['ent', 'edad', 'ah03d1', 'in02a10']].copy()
    n8 = n7[(n7['ah03d1'] == 1.0) & (n7['in02a10'] > 0.0)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_car_owners=('edad', 'mean'))
    n10 = n9.sort_values('avg_age_car_owners', ascending=False, kind='stable')

    return n10