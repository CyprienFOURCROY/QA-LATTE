import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(members_per_hh=('folio', 'count'))
    n3 = tables['ii_vlh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['vlh12a'] == 1.0)].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(robbed_households=('folio', 'count'))
    n7 = n6[(n6['robbed_households'] > 5.0)].copy()
    n8 = n7[['ent', 'robbed_households']].copy()
    n9 = n8.sort_values('robbed_households', ascending=False, kind='stable')
    n10 = n9.head(10)

    return n10