import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n2[(n2['crh04_1'] == 1.0)].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_value=('crh04_2', 'mean'))
    n6 = n5[(n5['avg_debt_value'] > 10000.0)].copy()
    n7 = n6[['ent', 'avg_debt_value']].copy()
    n8 = n7.sort_values('avg_debt_value', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9