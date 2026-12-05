import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(hh_members=('ls', 'count'))
    n3 = n2.sort_values('hh_members', ascending=False, kind='stable')
    n4 = n3.head(1)
    n5 = n4[['ent', 'hh_members']].copy()

    return n5