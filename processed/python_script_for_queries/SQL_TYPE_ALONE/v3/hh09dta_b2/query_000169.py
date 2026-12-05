import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n2[(n2['nna01'] == 1.0)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = n4[(n4['edad'] >= 18.0)].copy()
    n6 = n5.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(max_edad=('edad', 'max'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_edad=('max_edad', 'mean'))
    n8 = n7[['ent', 'avg_max_edad']].copy()

    return n8