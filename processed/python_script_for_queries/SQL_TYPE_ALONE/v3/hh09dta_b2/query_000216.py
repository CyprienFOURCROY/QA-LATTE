import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03a'] == 3.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_elec_value=('ah04e_2', 'mean'))
    n6 = n5[(n5['avg_elec_value'] > 500.0)].copy()
    n7 = n6[['ent', 'avg_elec_value']].copy()
    n8 = n7.sort_values('avg_elec_value', ascending=False, kind='stable')

    return n8