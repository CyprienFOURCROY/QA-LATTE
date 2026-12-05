import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02a'] == 1.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_portad'].copy()
    n7 = n5.rename(columns={'ls': 'ii_inr.ls'}).merge(n6.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_households=('folio', 'count'))
    n9 = n8.sort_values('n_households', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10