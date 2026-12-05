import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_household_age=('edad', 'mean'))
    n3 = tables['ii_in'].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_gov_income=('in02a10', 'sum'))
    n5 = pd.DataFrame({'global_mean_gov_income': [n3['in02a10'].mean()]})
    n6 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_nna'].copy()
    n8 = n7[(n7['nna01'] == 1.0)].copy()
    n9 = n6[n6['folio'].isin(n8['folio'])].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n10: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n10_scalar = n5['global_mean_gov_income'].item()
    n10 = n9[n9['total_gov_income'] > n10_scalar].copy()
    n11 = n10.sort_values('total_gov_income', ascending=False, kind='stable')
    n12 = n11.head(10)

    return n12