import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(cnt=('folio', 'count'))
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_value=('crh02_2', 'mean'))
    n7 = n6[['ent', 'avg_debt_value']].copy()

    return n7