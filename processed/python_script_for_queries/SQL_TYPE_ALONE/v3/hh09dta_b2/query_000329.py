import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(dummy_max=('rel', 'max'))
    n3 = n2[['folio', 'ent']].copy()
    n4 = tables['ii_ah'].copy()
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_electronic_value=('ah04e_2', 'sum'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_electronic_value=('hh_electronic_value', 'mean'), n_households=('hh_electronic_value', 'count'))

    return n7