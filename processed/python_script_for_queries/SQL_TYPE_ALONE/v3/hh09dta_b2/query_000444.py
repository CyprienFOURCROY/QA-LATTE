import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n2.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_wash_machine_val=('ah04f_2', 'max'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_wash_machine_val=('hh_wash_machine_val', 'mean'), n_households=('folio', 'count'))
    n6 = n5.sort_values('avg_hh_wash_machine_val', ascending=False, kind='stable')
    n7 = n6.head(5)

    return n7