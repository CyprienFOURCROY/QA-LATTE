import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(mean_vlh18=('vlh18', 'mean'))
    n3 = tables['ii_portad'].copy()
    n4 = n3[['folio', 'ent']].copy()
    n5 = tables['ii_nna'].copy()
    n6 = n5[(n5['nna01'] == 1)].copy()
    n7 = n2.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbery_state=('mean_vlh18', 'mean'))
    n10 = pd.DataFrame({'global_avg_robbery': [n8['mean_vlh18'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['global_avg_robbery'].item()
    n11 = n9[n9['avg_robbery_state'] > n11_scalar].copy()
    n12 = n11.sort_values('avg_robbery_state', ascending=False, kind='stable')
    n13 = n12.head(5)

    return n13