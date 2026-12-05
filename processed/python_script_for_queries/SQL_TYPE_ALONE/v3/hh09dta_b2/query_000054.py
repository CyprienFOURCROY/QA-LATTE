import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 60.0)].copy()
    n3 = n2[['folio', 'ent']].copy()
    n4 = tables['ii_in'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = n3[['folio', 'ent']].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_gov_prog_total=('in02a10', 'sum'))
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_gov_prog=('hh_gov_prog_total', 'mean'))

    return n9