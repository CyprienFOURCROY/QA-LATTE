import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_total_debt=('crh04_2', 'mean'), n_income_responses=('in01k_1', 'count'))
    n7 = n6[(n6['avg_total_debt'] > 10000) & (n6['n_income_responses'] > 20)].copy()
    n8 = n7.sort_values('avg_total_debt', ascending=False, kind='stable')
    n9 = n8[['ent', 'avg_total_debt', 'n_income_responses']].copy()

    return n9