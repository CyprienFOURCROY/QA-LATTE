import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 0)].copy()
    n3 = n2.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_age_hh=('edad', 'max'))
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_age_by_state=('max_age_hh', 'mean'))
    n5 = n4.sort_values('avg_max_age_by_state', ascending=False, kind='stable')
    n6 = n5.head(5)

    return n6