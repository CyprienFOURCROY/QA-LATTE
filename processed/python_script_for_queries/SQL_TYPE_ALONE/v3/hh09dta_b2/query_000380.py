import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n3 = tables['ii_ah'].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_house_val=('ah04a_2', 'mean'))
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_nna'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['nna01'] == 1.0)].copy()
    n9 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n10 = n9.head(4)

    return n10