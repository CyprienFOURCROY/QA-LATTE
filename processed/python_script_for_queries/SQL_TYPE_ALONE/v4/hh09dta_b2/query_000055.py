import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['crh03_1'] == 1) & (n5['inr02g'] == 3)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'))
    n8 = pd.DataFrame({'avg_n': [n7['n_households'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_n'].item()
    n9 = n7[n7['n_households'] > n9_scalar].copy()
    n10 = n9.sort_values('n_households', ascending=False, kind='stable')
    n11 = n10[['ent', 'n_households']].copy()

    return n11