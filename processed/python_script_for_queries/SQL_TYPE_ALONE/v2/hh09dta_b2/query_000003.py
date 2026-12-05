import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] >= 18.0)].copy()
    n3 = n2.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(n_adults_18plus=('ls', 'count'))
    n4 = tables['ii_ah'].copy()
    n5 = n4[(n4['ah04e_1'] == 1.0) & (n4['ah04e_2'] > 0.0)].copy()
    n6 = n5.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(electronics_value=('ah04e_2', 'max'))
    n7 = tables['ii_vlh'].copy()
    n8 = n7[(n7['vlh18a'] == 0.0)].copy()
    n9 = n3.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('electronics_value', 'count'), avg_electronics_value=('electronics_value', 'mean'))
    n12 = pd.DataFrame({'global_avg_electronics_value': [n10['electronics_value'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['global_avg_electronics_value'].item()
    n13 = n11[n11['avg_electronics_value'] > n13_scalar].copy()
    n14 = n13.sort_values('avg_electronics_value', ascending=False, kind='stable')
    n15 = n14[['ent', 'n_households', 'avg_electronics_value']].copy()
    n16 = n15.head(10)

    return n16