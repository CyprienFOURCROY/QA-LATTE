import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['ah03d'] == 1) & (n5['crh01_1a'] == 1) & (n5['edad'] > 50)].copy()
    n7 = n6[['folio', 'edad', 'ent']].copy()
    n8 = n7.sort_values('edad', ascending=False, kind='stable')
    n9 = n8.head(4)

    return n9