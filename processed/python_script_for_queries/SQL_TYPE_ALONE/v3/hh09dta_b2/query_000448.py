import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(members_per_hh=('folio', 'count'))
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna01'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_su'].copy()
    n7 = n6[(n6['su01'] == 1)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[['folio', 'ent', 'su03']].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_plots_per_hh=('su03', 'mean'), n_qualifying_hh=('folio', 'count'))
    n11 = pd.DataFrame({'global_avg_plots': [n9['su03'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['global_avg_plots'].item()
    n12 = n10[n10['avg_plots_per_hh'] > n12_scalar].copy()
    n13 = n12.sort_values('avg_plots_per_hh', ascending=False, kind='stable')
    n14 = n13.head(5)

    return n14