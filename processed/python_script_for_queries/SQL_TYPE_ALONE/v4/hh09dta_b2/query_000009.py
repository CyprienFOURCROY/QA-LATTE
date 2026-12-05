import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_se'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['su03'] >= 1)].copy()
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['se03ba_1'] == 1)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_total_plots=('su03', 'mean'))
    n9 = n8[(n8['n_households'] >= 5)].copy()
    n10 = n9.sort_values('avg_total_plots', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11