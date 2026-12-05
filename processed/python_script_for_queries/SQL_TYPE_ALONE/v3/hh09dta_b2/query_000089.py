import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['rel'] == 20.0)].copy()
    n3 = n2.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(max_edad_per_hh=('edad', 'max'))
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_age_by_state=('max_edad_per_hh', 'mean'))
    n5 = n4.sort_values('avg_max_age_by_state', ascending=False, kind='stable')

    return n5