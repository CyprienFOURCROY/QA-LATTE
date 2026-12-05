import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = n1[(n1['in01a3_1'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[['folio', 'ent', 'ls']].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_size=('ls', 'count'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_hh_size=('hh_size', 'sum'))

    return n7