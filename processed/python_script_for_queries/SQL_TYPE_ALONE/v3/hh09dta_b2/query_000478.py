import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh04'].isin([1, 2]))].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_inr'].copy()
    n6 = n5[(n5['inr02a'] == 1)].copy()
    n7 = n4.rename(columns={'ls': 'ii_portad.ls'}).merge(n6.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[['ent', 'edad']].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n10 = n9.sort_values('avg_edad', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11