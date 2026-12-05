import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = n1[(n1['in02a10'] > 0)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03d'] == 1.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_portad'].copy()
    n7 = n6.rename(columns={'ls': 'ii_portad.ls'}).merge(n5.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(mean_age_ent=('edad', 'mean'))
    n9 = n7.merge(n8, left_on='ent', right_on='ent', how='inner', sort=False)
    n10 = n9[(n9['edad'] > 18)].copy()

    return n10