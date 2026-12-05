import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh03_1'] == 1.0)].copy()
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_total_paid=('crh03_2', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_paid_per_state=('hh_total_paid', 'mean'))
    n7 = n6.sort_values('avg_hh_paid_per_state', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8