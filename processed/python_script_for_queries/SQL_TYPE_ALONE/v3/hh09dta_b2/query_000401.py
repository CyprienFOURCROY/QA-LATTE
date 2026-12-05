import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su01'] == 1.0)].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n3[(n3['inr02a'] == 1.0)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = tables['ii_portad'].copy()
    n7 = n6.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(dummy_count=('ls', 'count'))
    n8 = n7[['folio', 'ent']].copy()
    n9 = n5.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_fertilizer_expense=('su231', 'mean'), avg_seed_expense=('su234', 'mean'))
    n11 = n10[(n10['avg_fertilizer_expense'] > 150.0) & (n10['avg_seed_expense'] > 100.0)].copy()
    n12 = n11.sort_values('avg_fertilizer_expense', ascending=False, kind='stable')

    return n12