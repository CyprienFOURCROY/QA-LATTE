import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(household_n_members=('ls', 'count'))
    n5 = n4[n4['folio'].isin(n2['folio'])].copy()
    n6 = tables['ii_ah'].copy()
    n7 = n6[(n6['ah03g'] == 1.0) & (n6['ah04g_1'] == 1.0) & (n6['ah04g_2'] > 0)].copy()
    n8 = n7.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(household_domestic_value=('ah04g_2', 'sum'))
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_household_domestic_value=('household_domestic_value', 'mean'))
    n11 = pd.DataFrame({'national_avg_of_state_avgs': [n10['state_avg_household_domestic_value'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['national_avg_of_state_avgs'].item()
    n12 = n10[n10['state_avg_household_domestic_value'] > n12_scalar].copy()
    n13 = n12.sort_values('state_avg_household_domestic_value', ascending=False, kind='stable')
    n14 = n13[['ent', 'state_avg_household_domestic_value']].copy()

    return n14