import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad_hh=('edad', 'mean'))
    n3 = tables['ii_portad'].copy()
    n4 = pd.DataFrame({'global_avg_age': [n3['edad'].mean()]})
    n5 = tables['ii_in'].copy()
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n4) != 1:
        raise ValueError('scalar_filter n7: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n7_scalar = n4['global_avg_age'].item()
    n7 = n6[n6['avg_edad_hh'] > n7_scalar].copy()
    n8 = n7[(n7['in02a10'] > 0)].copy()
    n9 = n8.sort_values('in02a10', ascending=False, kind='stable')
    n10 = n9.head(4)
    n11 = n10[['folio', 'avg_edad_hh', 'in02a10']].copy()

    return n11