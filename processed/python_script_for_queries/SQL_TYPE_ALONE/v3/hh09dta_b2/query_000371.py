import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['inr02c'] == 1)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_qty_meat=('inr03c', 'mean'), n_households=('folio', 'count'))
    n6 = n5[(n5['n_households'] >= 1) & (n5['avg_qty_meat'] > 0)].copy()
    n7 = n6.sort_values('avg_qty_meat', ascending=False, kind='stable')
    n8 = n7[['ent', 'avg_qty_meat', 'n_households']].copy()

    return n8