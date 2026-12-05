import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n2[(n2['crh03_1'] == 3)].copy()
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1)].copy()
    n6 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), individual_count=('ls', 'count'))
    n9 = n8[(n8['individual_count'] > 1)].copy()
    n10 = n9.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10.head(3)

    return n11