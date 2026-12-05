import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['se01d'] == 1.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_affected=('edad', 'mean'), n_individuals_affected=('folio', 'count'))
    n6 = n5[(n5['n_individuals_affected'] >= 1)].copy()
    n7 = n6.sort_values('avg_age_affected', ascending=False, kind='stable')
    n8 = n7.head(5)
    n9 = n8[['ent', 'avg_age_affected', 'n_individuals_affected']].copy()

    return n9