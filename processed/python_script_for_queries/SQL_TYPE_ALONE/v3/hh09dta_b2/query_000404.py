import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(cnt_folio=('folio', 'count'))
    n3 = tables['ii_su'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['su01'] == 1.0)].copy()
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_fertilizer_exp=('su231', 'sum'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_fertilizer_exp=('hh_fertilizer_exp', 'mean'))
    n8 = n7.sort_values('avg_hh_fertilizer_exp', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9