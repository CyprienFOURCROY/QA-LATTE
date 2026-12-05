import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna01'] == 1)].copy()
    n5 = tables['ii_su'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_plots=('su03', 'mean'))
    n9 = n8[(n8['avg_plots'] > 0.5)].copy()
    n10 = n9.sort_values('avg_plots', ascending=False, kind='stable')
    n11 = n10[['folio', 'avg_plots']].copy()

    return n11