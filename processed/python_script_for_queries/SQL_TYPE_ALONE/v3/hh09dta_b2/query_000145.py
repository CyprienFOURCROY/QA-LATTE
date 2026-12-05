import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh04'].isin([1.0, 2.0]))].copy()
    n5 = n4[['folio']].copy()
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh02_1'] == 1.0)].copy()
    n8 = n7[['folio']].copy()
    n9 = n2[n2['folio'].isin(n5['folio'])].copy()
    n10 = n9[n9['folio'].isin(n8['folio'])].copy()
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_hh_age=('avg_age_per_hh', 'mean'), n_qualifying_hh=('folio', 'count'))
    n12 = n11.sort_values('state_avg_hh_age', ascending=False, kind='stable')

    return n12