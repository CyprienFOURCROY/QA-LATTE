import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_su'].copy()
    n4 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02a'] == 1.0)].copy()
    n7 = n6[(n6['su021'] == 1.0)].copy()
    n8 = pd.DataFrame({'avg_tractor_exp_owners': [n7['su235'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_tractor_exp_owners'].item()
    n9 = n7[n7['su235'] > n9_scalar].copy()
    n10 = pd.DataFrame({'mean_age_high_exp_owners': [n9['edad'].mean()]})

    return n10