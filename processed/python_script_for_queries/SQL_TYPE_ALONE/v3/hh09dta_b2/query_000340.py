import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n4 = tables['ii_su'].copy()
    n5 = n4[(n4['su021'] == 1)].copy()
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_fertilizer_expense=('su231', 'mean'))
    n8 = n7.sort_values('avg_fertilizer_expense', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9