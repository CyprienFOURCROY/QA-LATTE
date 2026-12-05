import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03a'] == 1.0)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_edad=('edad', 'max'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_edad=('max_edad', 'mean'))

    return n7