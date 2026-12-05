import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n4[(n4['ent'] == 20.0)].copy()
    n6 = n5[n5['folio'].isin(n3['folio'])].copy()
    n7 = n6.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_member_age=('edad', 'mean'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_avg_age=('avg_hh_member_age', 'mean'))
    n9 = n8[['ent', 'state_avg_avg_age']].copy()
    n10 = n9.sort_values('state_avg_avg_age', ascending=False, kind='stable')

    return n10