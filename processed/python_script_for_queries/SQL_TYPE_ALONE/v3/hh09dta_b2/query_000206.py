import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = n1[(n1['in03b'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_pronjag_households=('folio', 'count'))
    n6 = n5[(n5['n_pronjag_households'] >= 1)].copy()
    n7 = n6[['ent']].copy()
    n8 = tables['ii_portad'].copy()
    n9 = n8[n8['ent'].isin(n7['ent'])].copy()
    n10 = tables['ii_ah'].copy()
    n11 = n10[(n10['ah03d1'] == 1.0)].copy()
    n12 = n11.rename(columns={'ls': 'ii_ah.ls'}).merge(n9.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = n12.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_car_owners=('edad', 'mean'))
    n14 = n13.sort_values('avg_age_car_owners', ascending=False, kind='stable')
    n15 = n14.head(3)

    return n15