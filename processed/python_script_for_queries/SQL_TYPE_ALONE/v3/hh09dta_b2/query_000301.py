import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n2[(n2['su01'] == 1.0)].copy()
    n5 = n3[(n3['inr02c'] == 1.0)].copy()
    n6 = n1[n1['folio'].isin(n4['folio'])].copy()
    n7 = n6[n6['folio'].isin(n5['folio'])].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'), n_folios=('folio', 'count'))
    n9 = n8[(n8['avg_edad'] > 40.0)].copy()
    n10 = n9[['ent', 'avg_edad', 'n_folios']].copy()

    return n10