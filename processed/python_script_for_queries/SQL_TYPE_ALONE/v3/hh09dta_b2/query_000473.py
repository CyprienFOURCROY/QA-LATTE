import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_inr'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[['ent', 'edad', 'nna01', 'inr02a', 'inr03a']].copy()
    n7 = n6[(n6['nna01'] == 1) & (n6['inr02a'] == 1) & (n6['inr03a'] > 0)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_dairy_qty=('inr03a', 'mean'), avg_age=('edad', 'mean'))
    n9 = pd.DataFrame({'global_avg_dairy_qty': [n7['inr03a'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['global_avg_dairy_qty'].item()
    n10 = n8[n8['avg_dairy_qty'] > n10_scalar].copy()
    n11 = n10.sort_values('avg_age', ascending=False, kind='stable')

    return n11