import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n3 = n1[(n1['edad'] >= 18)].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(adult_count=('ls', 'count'))
    n5 = tables['ii_in'].copy()
    n6 = n5[(n5['in03a'] == 1)].copy()
    n7 = n6[['folio', 'in02a10']].copy()
    n8 = n7[n7['folio'].isin(n4['folio'])].copy()
    n9 = n8.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_mean_in02a10=('in02a10', 'mean'), n_households=('folio', 'count'))
    n11 = pd.DataFrame({'global_mean_in02a10': [n9['in02a10'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['global_mean_in02a10'].item()
    n12 = n10[n10['state_mean_in02a10'] >= n12_scalar].copy()
    n13 = n12.sort_values('state_mean_in02a10', ascending=False, kind='stable')
    n14 = n13[['ent', 'state_mean_in02a10', 'n_households']].copy()

    return n14