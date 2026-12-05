import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_in'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['crh02_1'] == 1) & (n5['in03a'] == 3)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n8 = n7.sort_values('avg_age', ascending=True, kind='stable')
    n9 = n8.head(5)

    return n9