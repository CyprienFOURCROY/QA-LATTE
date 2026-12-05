import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_su'].copy()
    n4 = n3[(n3['su021'] == 1)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = n1.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_total_debt=('crh04_2', 'mean'), household_count=('folio', 'count'))
    n8 = n7[(n7['avg_total_debt'] > 5000)].copy()
    n9 = n8.sort_values('avg_total_debt', ascending=False, kind='stable')
    n10 = n9.head(5)
    n11 = n10[['ent', 'avg_total_debt', 'household_count']].copy()

    return n11