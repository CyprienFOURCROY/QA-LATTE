import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_edad_hh=('edad', 'mean'))
    n3 = tables['ii_in'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_crh'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['crh02_1'] == 1) & (n6['in01b_1'] == 1) & (n6['crh02_2'] > 0)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_debt_by_state=('crh02_2', 'sum'), state_avg_age=('avg_edad_hh', 'mean'))
    n9 = n8[(n8['state_avg_age'] > 40)].copy()
    n10 = n9.sort_values('total_debt_by_state', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11