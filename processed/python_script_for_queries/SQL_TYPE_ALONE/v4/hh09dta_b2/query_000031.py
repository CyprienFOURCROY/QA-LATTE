import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_ah'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['inr02b'] == 1) & (n7['su01'] == 1) & (n7['ah04h_1'] == 1)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(hh_count=('folio', 'count'), avg_age=('edad', 'mean'))
    n10 = n9[(n9['hh_count'] >= 1)].copy()
    n11 = n10.sort_values('avg_age', ascending=False, kind='stable')
    n12 = n11.head(5)

    return n12