import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_member_age=('edad', 'mean'))
    n3 = tables['ii_su'].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh02_1'] == 1)].copy()
    n6 = n3[n3['folio'].isin(n5['folio'])].copy()
    n7 = n6.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['su01'], as_index=False, dropna=True, sort=True).agg(avg_worker_expense=('su237', 'mean'))
    n9 = n8.sort_values('avg_worker_expense', ascending=False, kind='stable')

    return n9