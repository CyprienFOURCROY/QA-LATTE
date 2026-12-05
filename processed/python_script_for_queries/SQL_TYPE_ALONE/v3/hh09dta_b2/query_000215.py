import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n3 = n2[(n2['avg_edad'] > 30.0)].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh01_1b'] == 2.0)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_inr'].copy()
    n8 = n7[(n7['inr02a'] == 1.0)].copy()
    n10 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.sort_values('avg_edad', ascending=False, kind='stable')
    n12 = n11.head(10)

    return n12