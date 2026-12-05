import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'))
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1.0)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(debt_amt=('crh02_2', 'mean'))
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_age=('avg_age_hh', 'mean'), state_avg_debt=('debt_amt', 'mean'))
    n8 = n7.sort_values('state_avg_debt', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9