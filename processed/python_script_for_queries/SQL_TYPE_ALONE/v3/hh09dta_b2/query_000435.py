import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(house_value_hh=('ah04a_2', 'max'))
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_house_value=('house_value_hh', 'mean'), n_households=('folio', 'count'))
    n7 = n6.sort_values('avg_house_value', ascending=False, kind='stable')

    return n7