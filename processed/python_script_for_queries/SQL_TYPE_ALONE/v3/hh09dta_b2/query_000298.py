import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = tables['ii_se'].copy()
    n4 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['se01d'] == 1)].copy()
    n7 = n6[(n6['ah03d1'] == 1)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_disaster_car=('edad', 'mean'), qualifying_hh_count=('folio', 'count'))
    n9 = n8[(n8['qualifying_hh_count'] >= 2)].copy()
    n10 = n9.sort_values('avg_age_disaster_car', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11