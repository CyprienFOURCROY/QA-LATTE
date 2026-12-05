import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh02_1'] == 1)].copy()
    n6 = n5[['folio']].copy()
    n7 = n3.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_portad'].copy()
    n9 = n8[n8['folio'].isin(n7['folio'])].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n11 = n10[(n10['avg_edad'] > 30)].copy()
    n12 = n11[['ent', 'avg_edad']].copy()

    return n12