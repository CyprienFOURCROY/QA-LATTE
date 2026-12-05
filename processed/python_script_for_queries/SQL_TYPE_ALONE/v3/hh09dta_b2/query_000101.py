import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh02_1'] == 1.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_debt=('crh02_2', 'mean'))
    n6 = n5[(n5['avg_debt'] >= 2000.0)].copy()
    n7 = n6.sort_values('avg_debt', ascending=False, kind='stable')
    n8 = n7.head(5)
    n9 = n8[['ent', 'n_households', 'avg_debt']].copy()

    return n9