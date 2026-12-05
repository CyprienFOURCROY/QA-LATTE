import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n2[(n2['ah03d'] == 1.0)].copy()
    n4 = n1[n1['folio'].isin(n3['folio'])].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n5[(n5['crh04_1'] == 1.0)].copy()
    n7 = n4.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(household_debt=('crh04_2', 'max'))
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_per_state=('household_debt', 'mean'))
    n10 = n9.sort_values('avg_debt_per_state', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11