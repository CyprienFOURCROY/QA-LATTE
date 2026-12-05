import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n2[(n2['su01'] == 1.0)].copy()
    n5 = n3[(n3['crh02_1'] == 1.0)].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n1[['folio', 'ent']].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_workers_expense=('su237', 'mean'))
    n10 = n9.sort_values('avg_workers_expense', ascending=False, kind='stable')

    return n10