import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_members=('folio', 'count'))
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in01e_1'] == 1)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_pension_total=('in01e_2', 'sum'))
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_pension=('hh_pension_total', 'mean'))
    n8 = n7.sort_values('avg_hh_pension', ascending=False, kind='stable')

    return n8