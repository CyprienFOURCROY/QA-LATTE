import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah04e_1'] == 1.0) & (n3['ah04e_2'] > 0.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_elec_value=('ah04e_2', 'mean'))
    n6 = n5[(n5['n_households'] >= 3.0) & (n5['avg_elec_value'] > 1000.0)].copy()
    n7 = n6[['ent', 'n_households', 'avg_elec_value']].copy()
    n8 = n7.sort_values('avg_elec_value', ascending=False, kind='stable')
    n9 = n8.head(10)

    return n9