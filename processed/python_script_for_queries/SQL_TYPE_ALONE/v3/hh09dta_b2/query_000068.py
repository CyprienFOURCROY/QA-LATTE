import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = n1[(n1['in02a10'] > 0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['crh02_1'] == 1) & (n4['crh01_1a'] == 1)].copy()
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh02_1'] == 1)].copy()
    n8 = pd.DataFrame({'avg_debt_val': [n7['crh02_2'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_debt_val'].item()
    n9 = n5[n5['crh02_2'] > n9_scalar].copy()
    n10 = tables['ii_portad'].copy()
    n11 = n9.merge(n10, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11[(n11['edad'] > 18)].copy()
    n13 = n12.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_adults=('edad', 'count'))
    n14 = pd.DataFrame({'total_qualifying_households': [n13['folio'].count()], 'total_adults_in_qualifying_hh': [n13['n_adults'].sum()]})

    return n14