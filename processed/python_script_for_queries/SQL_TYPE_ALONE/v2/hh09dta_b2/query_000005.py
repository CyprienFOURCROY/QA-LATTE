import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh13a'] >= 1)].copy()
    n3 = pd.DataFrame({'avg_robbery_since2005_among_victims': [n2['vlh13a'].mean()]})
    if len(n3) != 1:
        raise ValueError('scalar_filter n4: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n4_scalar = n3['avg_robbery_since2005_among_victims'].item()
    n4 = n2[n2['vlh13a'] > n4_scalar].copy()
    n5 = n4[['folio', 'vlh13a']].copy()
    n6 = tables['ii_inr'].copy()
    n7 = n6[(n6['inr02d'] == 1)].copy()
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_egg_producer_members=('ls', 'count'))
    n9 = tables['ii_ah'].copy()
    n10 = n9.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(sum_wash_stove_value=('ah04f_2', 'sum'))
    n11 = n5[n5['folio'].isin(n8['folio'])].copy()
    n12 = n11.merge(n10, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = pd.DataFrame({'avg_wash_stove_value_above_avg_rob_eggprod': [n12['sum_wash_stove_value'].mean()]})

    return n13