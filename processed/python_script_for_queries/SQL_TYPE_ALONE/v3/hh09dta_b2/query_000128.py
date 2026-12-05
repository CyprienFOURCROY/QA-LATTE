import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02a'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[(n3['ent'] == 20.0)].copy()
    n5 = n2.rename(columns={'ls': 'ii_inr.ls'}).merge(n4.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_su'].copy()
    n7 = n6[(n6['su01'] == 1.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_dairy_producers=('folio', 'count'), n_with_fertilizer_expense=('su231', 'count'))

    return n9