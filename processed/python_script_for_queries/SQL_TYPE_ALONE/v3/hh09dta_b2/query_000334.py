import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_household_size=('ls', 'count'))
    n3 = n2.sort_values('avg_household_size', ascending=False, kind='stable')
    n4 = n3.head(5)

    return n4