import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['se05_1a'] == 1.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_borrowed=('folio', 'count'))
    n6 = n5[(n5['n_borrowed'] >= 50)].copy()
    n7 = n6.sort_values('n_borrowed', ascending=False, kind='stable')
    n8 = n7.head(5)
    n9 = n8[['ent', 'n_borrowed']].copy()

    return n9