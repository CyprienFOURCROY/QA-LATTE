import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh04_1'] == 1)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_total_debt=('crh04_2', 'mean'), household_count=('folio', 'count'))
    n6 = n5[(n5['avg_total_debt'] > 0) & (n5['household_count'] >= 5)].copy()
    n7 = n6.sort_values('avg_total_debt', ascending=False, kind='stable')
    n8 = n7.head(10)

    return n8