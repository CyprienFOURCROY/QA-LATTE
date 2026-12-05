import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] >= 18.0)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03m'] == 1.0)].copy()
    n5 = n4[['folio']].copy()
    n6 = n2[n2['folio'].isin(n5['folio'])].copy()
    n7 = n6[['ent', 'folio']].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(poultry_households=('folio', 'count'))
    n9 = n8.sort_values('poultry_households', ascending=False, kind='stable')

    return n9