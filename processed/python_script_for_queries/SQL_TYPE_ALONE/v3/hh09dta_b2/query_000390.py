import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 60.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(elderly_count=('edad', 'count'))
    n4 = tables['ii_vlh'].copy()
    n5 = n4[(n4['vlh01j_1'] == 1.0)].copy()
    n6 = n3[n3['folio'].isin(n5['folio'])].copy()
    n7 = tables['ii_ah'].copy()
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(house_value=('ah04a_2', 'max'))
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = pd.DataFrame({'avg_house_value': [n9['house_value'].mean()]})

    return n10