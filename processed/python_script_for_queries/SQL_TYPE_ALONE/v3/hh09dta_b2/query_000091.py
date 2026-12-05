import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_portad'].copy()
    n5 = n3.rename(columns={'ls': 'ii_ah.ls'}).merge(n4.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['in02a10'] > 0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_housing_value=('ah04a_2', 'mean'), n_households=('folio', 'count'))
    n8 = n7[(n7['avg_housing_value'] >= 50000)].copy()
    n9 = n8.sort_values('avg_housing_value', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10