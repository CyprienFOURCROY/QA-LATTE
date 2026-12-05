import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = tables['ii_su'].copy()
    n4 = tables['ii_in'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['nna01'] == 1)].copy()
    n7 = n6.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['su03'] >= 1)].copy()
    n9 = n8.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['in01b_1'] == 1)].copy()
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_plots=('su03', 'mean'))
    n12 = n11[(n11['n_households'] >= 1) & (n11['avg_plots'] > 0)].copy()
    n13 = n12[['ent', 'n_households', 'avg_plots']].copy()
    n14 = n13.sort_values('avg_plots', ascending=False, kind='stable')
    n15 = n14.head(10)

    return n15