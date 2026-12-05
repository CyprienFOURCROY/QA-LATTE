import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_ah'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['edad'] > 30)].copy()
    n7 = n6[(n6['ah03d1'] == 1)].copy()
    n8 = n7[(n7['in02a10'] > 0)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_housing_value=('ah04a_2', 'mean'))
    n10 = n9.sort_values('avg_housing_value', ascending=False, kind='stable')
    n11 = n10.head(3)

    return n11