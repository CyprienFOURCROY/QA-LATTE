import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01c'] == 1)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), n_with_house_value=('ah04a_2', 'count'))
    n8 = n7.sort_values('n_households', ascending=False, kind='stable')
    n9 = n8.head(10)

    return n9