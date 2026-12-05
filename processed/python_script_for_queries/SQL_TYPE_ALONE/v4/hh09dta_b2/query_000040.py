import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02f'] == 1)].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_portad'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent', 'nna01'], as_index=False, dropna=True, sort=True).agg(total_households=('folio', 'count'), recorded_nna02=('nna02', 'count'), avg_age=('edad', 'mean'))
    n8 = n7.sort_values('total_households', ascending=False, kind='stable')
    n9 = n8[['ent', 'nna01', 'total_households', 'recorded_nna02', 'avg_age']].copy()
    n10 = n9.head(50)

    return n10