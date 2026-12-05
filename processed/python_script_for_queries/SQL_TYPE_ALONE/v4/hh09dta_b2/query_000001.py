import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['inr02i'] == 1)].copy()
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['crh04_1'] == 1)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt=('crh04_2', 'mean'))
    n10 = n8.sort_values('avg_debt', ascending=False, kind='stable')
    n11 = n10.head(5)
    n12 = n11[['ent', 'avg_debt']].copy()

    return n12