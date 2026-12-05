import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03d'] == 1.0)].copy()
    n5 = n4[['folio']].copy()
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_se'].copy()
    n8 = n7[(n7['se01e'] == 1.0)].copy()
    n9 = n8[['folio']].copy()
    n10 = n6.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10[(n10['avg_edad'] > 35.0)].copy()
    n12 = pd.DataFrame({'mean_age_qualified': [n11['avg_edad'].mean()], 'n_qualified': [n11['folio'].count()]})

    return n12