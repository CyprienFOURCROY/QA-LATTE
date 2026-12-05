import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['crh03_1'] == 1.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_debt_paid=('crh03_2', 'mean'))
    n6 = n5[(n5['n_households'] >= 10) & (n5['avg_debt_paid'] > 0)].copy()
    n7 = n6.sort_values('avg_debt_paid', ascending=False, kind='stable')
    n8 = n7[['ent', 'n_households', 'avg_debt_paid']].copy()

    return n8