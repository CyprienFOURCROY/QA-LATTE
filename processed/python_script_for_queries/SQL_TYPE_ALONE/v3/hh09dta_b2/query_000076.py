import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_age_interviewed=('edad', 'mean'), count_owns_house=('ah03a', 'count'))
    n5 = n4[(n4['n_households'] >= 5)].copy()
    n6 = n5[['ent', 'n_households', 'avg_age_interviewed', 'count_owns_house']].copy()
    n7 = n6.sort_values('count_owns_house', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8