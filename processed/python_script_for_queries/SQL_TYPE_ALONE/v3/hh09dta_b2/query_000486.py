import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02a'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.rename(columns={'ls': 'ii_inr.ls'}).merge(n3.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_dairy_qty_12m=('inr03a', 'mean'))
    n6 = n5[(n5['n_households'] >= 5) & (n5['avg_dairy_qty_12m'] > 0.0)].copy()
    n7 = n6.sort_values('avg_dairy_qty_12m', ascending=False, kind='stable')
    n8 = n7[['ent', 'avg_dairy_qty_12m', 'n_households']].copy()

    return n8