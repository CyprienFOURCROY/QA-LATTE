import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1.0)].copy()
    n3 = tables['ii_inr'].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n3.rename(columns={'ls': 'ii_inr.ls'}).merge(n4.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[n5['folio'].isin(n2['folio'])].copy()
    n7 = n6.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_total_dairy_qty=('inr03a', 'sum'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_dairy_qty=('hh_total_dairy_qty', 'mean'))
    n9 = n8.sort_values('avg_hh_dairy_qty', ascending=False, kind='stable')
    n10 = n9.head(2)
    n11 = n10[['ent', 'avg_hh_dairy_qty']].copy()

    return n11