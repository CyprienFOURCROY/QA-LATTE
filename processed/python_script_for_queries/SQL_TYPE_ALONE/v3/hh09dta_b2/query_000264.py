import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_edad_per_hh=('edad', 'max'))
    n3 = n2.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_edad_per_state=('max_edad_per_hh', 'mean'))

    return n3