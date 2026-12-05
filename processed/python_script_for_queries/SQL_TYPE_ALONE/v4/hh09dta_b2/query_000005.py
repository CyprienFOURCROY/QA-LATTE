import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n2[(n2['su021'] == 1.0)].copy()
    n5 = n3[(n3['inr02d'] == 1.0)].copy()
    n6 = n1.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_age=('edad', 'mean'))
    n9 = n8[(n8['n_households'] >= 2)].copy()
    n10 = n9[['ent', 'n_households', 'avg_age']].copy()

    return n10