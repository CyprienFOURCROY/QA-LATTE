import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = tables['ii_se'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['vlh07b'] == 1) & (n5['se01d'] == 1)].copy()
    n7 = pd.DataFrame({'global_mean_edad': [n6['edad'].mean()]})
    n8 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_mean_edad=('edad', 'mean'))
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['global_mean_edad'].item()
    n9 = n8[n8['state_mean_edad'] > n9_scalar].copy()
    n10 = n9.sort_values('state_mean_edad', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11