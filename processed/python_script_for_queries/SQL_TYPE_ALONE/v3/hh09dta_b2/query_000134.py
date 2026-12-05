import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_members=('ls', 'count'))
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1.0)].copy()
    n5 = n4.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(total_debt_per_hh=('crh02_2', 'sum'))
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_debt_in_state=('total_debt_per_hh', 'max'))
    n8 = n7.sort_values('max_debt_in_state', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9