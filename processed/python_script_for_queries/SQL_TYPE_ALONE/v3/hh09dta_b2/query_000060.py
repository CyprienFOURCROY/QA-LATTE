import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_age=('edad', 'mean'))
    n3 = tables['ii_vlh'].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['vlh04'].isin([1, 2])) & (n6['crh02_1'] == 1)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_total_debt=('crh04_2', 'mean'))
    n9 = n8.sort_values('avg_total_debt', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10