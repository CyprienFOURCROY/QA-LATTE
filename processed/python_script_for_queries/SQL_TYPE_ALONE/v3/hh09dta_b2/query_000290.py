import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n4 = tables['ii_in'].copy()
    n5 = n4[(n4['in02a2'] > 0.0)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[['folio', 'avg_age', 'in02a2']].copy()
    n8 = n7.sort_values('avg_age', ascending=False, kind='stable')
    n9 = n8.head(4)

    return n9