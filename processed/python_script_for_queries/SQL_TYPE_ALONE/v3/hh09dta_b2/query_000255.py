import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'), hh_size=('folio', 'count'))
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_debt=('crh02_2', 'sum'))
    n6 = tables['ii_vlh'].copy()
    n7 = n6[(n6['vlh04'] != 1)].copy()
    n8 = n7.groupby(['folio', 'vlh04'], as_index=False, dropna=True, sort=True).agg(vlh_count=('folio', 'count'))
    n9 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['ent', 'vlh04'], as_index=False, dropna=True, sort=True).agg(avg_debt=('total_debt', 'mean'), avg_age_state=('avg_age_hh', 'mean'), n_households=('folio', 'count'))
    n12 = n11.sort_values('avg_debt', ascending=False, kind='stable')
    n13 = n12.head(10)

    return n13