import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'), n_members=('ls', 'count'))
    n4 = pd.DataFrame({'state_mean_avg_edad': [n3['avg_edad'].mean()]})
    if len(n4) != 1:
        raise ValueError('scalar_filter n5: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n5_scalar = n4['state_mean_avg_edad'].item()
    n5 = n3[n3['avg_edad'] > n5_scalar].copy()
    n6 = tables['ii_nna'].copy()
    n7 = n6[(n6['nna01'] == 1.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = tables['ii_crh'].copy()
    n10 = n9[(n9['crh02_1'].isin([1.0, 2.0]))].copy()
    n11 = n10[['folio', 'crh02_1']].copy()
    n12 = n8.merge(n11, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = tables['ii_vlh'].copy()
    n14 = n13[(n13['vlh04'].isin([1.0, 2.0]))].copy()
    n15 = n14[['folio', 'vlh04']].copy()
    n16 = n12.merge(n15, left_on='folio', right_on='folio', how='inner', sort=False)
    n17 = n16.groupby(['crh02_1'], as_index=False, dropna=True, sort=True).agg(n_safe_households=('vlh04', 'count'))
    n18 = n17.sort_values('n_safe_households', ascending=False, kind='stable')

    return n18