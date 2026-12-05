import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(folio_count=('folio', 'count'))
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se01d'] == 1.0)].copy()
    n5 = tables['ii_su'].copy()
    n6 = n5.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = pd.DataFrame({'avg_workers_expense': [n7['su237'].mean()], 'household_count': [n7['folio'].count()]})
    n9 = n8.sort_values('avg_workers_expense', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10