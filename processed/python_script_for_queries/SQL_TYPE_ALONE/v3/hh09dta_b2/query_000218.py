import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.rename(columns={'ls': 'ii_portad.ls'}).merge(n3.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 14) & (n5['crh01_1a'] == 1.0) & (n5['crh03_1'] == 3.0)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(owns_car=('ah03d1', 'count'))
    n8 = n7.groupby(['owns_car'], as_index=False, dropna=True, sort=True).agg(num_households=('folio', 'count'))
    n9 = n8.sort_values('num_households', ascending=False, kind='stable')

    return n9