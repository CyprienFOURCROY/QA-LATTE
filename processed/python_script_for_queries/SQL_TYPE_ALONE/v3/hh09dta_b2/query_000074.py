import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 0)].copy()
    n3 = n2.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'))
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_hh_avg_age=('avg_age_hh', 'max'))
    n5 = n4.sort_values('max_hh_avg_age', ascending=False, kind='stable')
    n6 = n5.head(5)
    n7 = n6[['ent', 'max_hh_avg_age']].copy()

    return n7