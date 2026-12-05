import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[['ent', 'folio', 'vlh18a']].copy()
    n5 = n4.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(household_rob_count=('vlh18a', 'max'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_household_rob_count=('household_rob_count', 'mean'))
    n7 = n6.sort_values('avg_household_rob_count', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8