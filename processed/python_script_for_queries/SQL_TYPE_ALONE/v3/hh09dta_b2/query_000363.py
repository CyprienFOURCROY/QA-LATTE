import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_inr'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[['ent', 'edad', 'folio', 'vlh04', 'inr02a']].copy()
    n7 = n6[(n6['vlh04'].isin([3.0, 4.0])) & (n6['inr02a'] == 1.0)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n9 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10