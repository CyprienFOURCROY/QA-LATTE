import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['in03a'] == 1)].copy()
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_avg_age_per_state=('avg_age_per_hh', 'max'))
    n7 = n6.sort_values('max_avg_age_per_state', ascending=False, kind='stable')

    return n7