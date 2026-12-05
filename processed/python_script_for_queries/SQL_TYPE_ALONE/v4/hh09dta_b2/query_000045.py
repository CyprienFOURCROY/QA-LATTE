import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02b'] == 1.0) & (n5['crh03_2'] > 0.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_money_paid=('crh03_2', 'mean'), n_households=('folio', 'count'))
    n8 = n7[(n7['avg_money_paid'] > 0.0)].copy()
    n9 = n8.sort_values('avg_money_paid', ascending=False, kind='stable')
    n10 = n9[['ent', 'avg_money_paid', 'n_households']].copy()

    return n10