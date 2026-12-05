import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['crh02_1'] == 1) & (n5['ah03a'] == 1) & (n5['crh04_2'] > 0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_homeowners=('crh04_2', 'mean'))
    n8 = n5[(n5['crh04_2'] > 0)].copy()
    n9 = pd.DataFrame({'global_avg_debt': [n8['crh04_2'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['global_avg_debt'].item()
    n10 = n7[n7['avg_debt_homeowners'] > n10_scalar].copy()

    return n10