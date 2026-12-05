import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02d'] == 1)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(portad_count=('ent', 'count'))
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_ah'].copy()
    n7 = n6[(n6['ah03m'] == 1)].copy()
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(poultry_hh_member_reports=('ls', 'count'))
    n9 = n5[n5['folio'].isin(n8['folio'])].copy()
    n10 = n9.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_eggs_sold_last_month=('inr04d', 'sum'))
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_max_hh_eggs_sold_last_month=('hh_eggs_sold_last_month', 'max'))
    n12 = n11.sort_values('state_max_hh_eggs_sold_last_month', ascending=False, kind='stable')
    n13 = n12.head(5)

    return n13