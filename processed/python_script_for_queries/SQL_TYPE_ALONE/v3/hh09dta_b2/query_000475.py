import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n3 = tables['ii_inr'].copy()
    n4 = n3[(n3['inr05a_1'] == 1.0)].copy()
    n6 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n8 = n7.head(13)
    n9 = n8[['folio', 'avg_age']].copy()

    return n9