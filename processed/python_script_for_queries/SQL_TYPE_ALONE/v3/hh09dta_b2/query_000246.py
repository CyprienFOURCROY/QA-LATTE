import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['se01c'] == 1.0)].copy()
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['crh01_1a'] == 1.0)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_age=('edad', 'mean'))
    n9 = n8[(n8['n_households'] >= 50)].copy()
    n10 = n9.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10.head(5)
    n12 = n11[['ent', 'n_households', 'avg_age']].copy()

    return n12