import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh04_1'] == 1)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_debt=('crh04_2', 'sum'))
    n6 = tables['ii_vlh'].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(robbery_count=('vlh18a', 'sum'))
    n8 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['avg_age'] > 35) & (n9['total_debt'] > 50000)].copy()
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(mean_robbery_by_state=('robbery_count', 'mean'))
    n12 = n11.sort_values('mean_robbery_by_state', ascending=False, kind='stable')
    n13 = n12.head(5)

    return n13