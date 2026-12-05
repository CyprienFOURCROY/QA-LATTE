import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n3 = tables['ii_inr'].copy()
    n4 = n3[(n3['inr02a'] == 1.0)].copy()
    n6 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n9 = n8.head(8)

    return n9