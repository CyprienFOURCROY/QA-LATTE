import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_dairy_total=('inr03a', 'sum'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_hh_dairy=('hh_dairy_total', 'max'))

    return n5