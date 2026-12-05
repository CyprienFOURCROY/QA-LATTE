import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02c'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_meat_sellers=('edad', 'mean'), n_individuals=('folio', 'count'))
    n6 = n5[(n5['avg_age_meat_sellers'] > 40.0)].copy()
    n7 = n6.sort_values('avg_age_meat_sellers', ascending=False, kind='stable')
    n8 = n7.head(4)
    n9 = n8[['ent', 'avg_age_meat_sellers', 'n_individuals']].copy()

    return n9