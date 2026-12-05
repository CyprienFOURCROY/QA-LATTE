import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_edad=('edad', 'max'))
    n3 = n2.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_edad=('max_edad', 'mean'))
    n4 = n3[['ent', 'avg_max_edad']].copy()
    n5 = n4.sort_values('avg_max_edad', ascending=True, kind='stable')

    return n5