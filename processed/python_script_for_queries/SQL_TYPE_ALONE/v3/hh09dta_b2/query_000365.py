import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_members=('folio', 'count'))
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh04_1'] == 1.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_debt=('crh04_2', 'sum'), mean_household_age=('avg_age', 'mean'), household_count=('folio', 'count'))
    n7 = n6.sort_values('total_debt', ascending=False, kind='stable')
    n8 = n7.head(10)

    return n8