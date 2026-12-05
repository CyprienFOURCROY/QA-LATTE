import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'))
    n3 = n2.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_hh_avg_age=('avg_age_hh', 'max'))
    n4 = n3.sort_values('max_hh_avg_age', ascending=False, kind='stable')
    n5 = n4.head(5)

    return n5