import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbery_since_2005=('vlh18a', 'mean'), avg_household_age=('edad', 'mean'), household_count=('folio', 'count'))
    n5 = n4[(n4['avg_robbery_since_2005'] > 0.05)].copy()
    n6 = n5[['ent', 'avg_robbery_since_2005', 'avg_household_age', 'household_count']].copy()
    n7 = n6.sort_values('avg_robbery_since_2005', ascending=False, kind='stable')

    return n7