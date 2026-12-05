import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n2.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_housing_val=('ah04a_2', 'mean'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_avg_housing_val=('avg_housing_val', 'max'))
    n6 = n5.sort_values('max_avg_housing_val', ascending=False, kind='stable')
    n7 = n6.head(5)

    return n7