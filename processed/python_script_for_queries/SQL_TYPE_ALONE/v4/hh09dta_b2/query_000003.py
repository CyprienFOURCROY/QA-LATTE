import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh01j_1'] == 1)].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='left', sort=False)
    n5 = tables['ii_su'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='left', sort=False)
    n7 = tables['ii_su'].copy()
    n8 = pd.DataFrame({'global_avg_su03': [n7['su03'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['global_avg_su03'].item()
    n9 = n6[n6['su03'] > n9_scalar].copy()
    n10 = n9.groupby(['vlh04'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_businesses=('nna02', 'mean'))
    n11 = n10.sort_values('avg_businesses', ascending=False, kind='stable')
    n12 = n11.head(5)

    return n12