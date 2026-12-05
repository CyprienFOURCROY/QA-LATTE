import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 1)].copy()
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_home_val=('ah04a_2', 'max'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_home_val=('hh_home_val', 'mean'))
    n7 = n6.sort_values('avg_hh_home_val', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8