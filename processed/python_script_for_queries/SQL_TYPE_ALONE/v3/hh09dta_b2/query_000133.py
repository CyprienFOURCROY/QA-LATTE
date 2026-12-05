import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01')].copy()
    n3 = tables['ii_se'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_nna'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['se01d'] == 1) & (n6['nna01'] == 1)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'), count_hh=('folio', 'count'))
    n9 = n8.sort_values('count_hh', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10