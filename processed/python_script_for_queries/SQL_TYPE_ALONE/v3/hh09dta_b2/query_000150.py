import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh04'].isin([3, 4]))].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna01'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh03_1'] == 1)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = tables['ii_portad'].copy()
    n10 = n8.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(household_debt_paid=('crh03_2', 'max'))
    n12 = n11.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_by_state=('household_debt_paid', 'mean'))
    n13 = n12.sort_values('avg_debt_by_state', ascending=False, kind='stable')
    n14 = n13.head(5)

    return n14