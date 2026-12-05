import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n2[(n2['nna01'] == 1.0)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_age_hh=('edad', 'max'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_age_state=('max_age_hh', 'mean'))

    return n6