import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_edad_hh=('edad', 'mean'))
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se01d'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_state=('avg_edad_hh', 'mean'), n_households=('folio', 'count'))
    n7 = n6[(n6['n_households'] >= 5)].copy()
    n8 = n7.sort_values('avg_age_state', ascending=False, kind='stable')
    n9 = n8.head(3)
    n10 = n9[['ent', 'avg_age_state', 'n_households']].copy()

    return n10