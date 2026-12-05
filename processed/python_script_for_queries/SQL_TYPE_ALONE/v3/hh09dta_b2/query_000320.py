import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(sum_su231=('su231', 'sum'))
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna01'] == 1.0)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(nna_count=('folio', 'count'))
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_portad'].copy()
    n8 = n7[['folio', 'ent']].copy()
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_fertilizer_exp=('sum_su231', 'mean'))
    n11 = n10.sort_values('avg_fertilizer_exp', ascending=False, kind='stable')
    n12 = n11.head(5)

    return n12