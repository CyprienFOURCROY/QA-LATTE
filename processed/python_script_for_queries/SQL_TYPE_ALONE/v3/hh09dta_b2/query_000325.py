import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_household_age=('edad', 'mean'))
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh04'].isin([3, 4]))].copy()
    n5 = tables['ii_se'].copy()
    n6 = n5[(n5['se01a'] == 1)].copy()
    n7 = n4.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.sort_values('avg_household_age', ascending=False, kind='stable')
    n10 = n9.head(9)

    return n10