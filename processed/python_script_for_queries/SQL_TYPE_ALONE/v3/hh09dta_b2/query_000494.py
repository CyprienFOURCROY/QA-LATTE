import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['rel'] == 20.0)].copy()
    n3 = n2.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(oldest_member_age=('edad', 'max'))
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_oldest_member_age=('oldest_member_age', 'mean'))

    return n4