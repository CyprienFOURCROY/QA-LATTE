import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = tables['ii_nna'].copy()
    n5 = tables['ii_vlh'].copy()
    n6 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['ah03d1'] == 1) & (n9['nna01'] == 1) & (n9['vlh01b'] == 1)].copy()
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_recorded_debts=('crh04_2', 'count'), n_households=('folio', 'count'), mean_debt=('crh04_2', 'mean'))
    n12 = pd.DataFrame({'global_mean_debt': [n9['crh04_2'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['global_mean_debt'].item()
    n13 = n11[n11['mean_debt'] >= n13_scalar].copy()
    n14 = n13.sort_values('n_recorded_debts', ascending=False, kind='stable')
    n15 = n14.head(5)

    return n15