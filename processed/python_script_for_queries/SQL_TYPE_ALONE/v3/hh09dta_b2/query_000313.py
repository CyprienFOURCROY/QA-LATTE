import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_inr'].copy()
    n5 = n3.merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20.0)].copy()
    n7 = pd.DataFrame({'overall_avg_age': [n6['edad'].mean()]})
    n8 = n5[(n5['ent'] == 20.0) & (n5['ah03d'] == 1.0) & (n5['inr02a'] == 1.0)].copy()
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['overall_avg_age'].item()
    n9 = n8[n8['edad'] > n9_scalar].copy()
    n10 = pd.DataFrame({'count_elderly_qualifying': [n9['edad'].count()]})

    return n10