import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_vlh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ah03d'] == 1.0) & (n5['vlh04'].isin([3.0, 4.0])) & (n5['ah04e_1'] == 1.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_elec_val=('ah04e_2', 'sum'), n_households=('folio', 'count'))
    n8 = n7[['ent', 'total_elec_val', 'n_households']].copy()
    n9 = n8.sort_values('total_elec_val', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10