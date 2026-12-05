import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03a'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.rename(columns={'ls': 'ii_ah.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_house_val=('ah04a_2', 'mean'), n_homes=('folio', 'count'))
    n6 = n5[(n5['avg_house_val'] > 150000.0) & (n5['n_homes'] >= 20.0)].copy()
    n7 = n6[['ent', 'avg_house_val', 'n_homes']].copy()
    n8 = n7.sort_values('avg_house_val', ascending=False, kind='stable')
    n9 = n8.head(10)

    return n9