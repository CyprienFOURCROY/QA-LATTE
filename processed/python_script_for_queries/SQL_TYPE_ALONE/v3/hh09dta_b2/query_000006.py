import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh02_1'] == 1.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt=('crh02_2', 'mean'), n_hh=('crh02_2', 'count'))
    n6 = n5[(n5['avg_debt'] > 10000.0)].copy()
    n7 = n6[['ent', 'avg_debt', 'n_hh']].copy()
    n8 = n7.sort_values('avg_debt', ascending=False, kind='stable')
    n9 = n8.head(10)

    return n9